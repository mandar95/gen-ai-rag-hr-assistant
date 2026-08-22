import hashlib
import os
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from langchain_core.documents import Document
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_chroma import Chroma
from langchain_text_splitters import RecursiveCharacterTextSplitter


# ==================================================
# 1. Load environment variables
# ==================================================

load_dotenv()


# ==================================================
# 2. Create FastAPI application
# ==================================================

app = FastAPI()


# ==================================================
# 3. Allow React frontend
# ==================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==================================================
# 4. Chat message model
# ==================================================

class ChatMessage(BaseModel):
    role: str
    content: str


# ==================================================
# 5. Request model
# ==================================================

class QuestionRequest(BaseModel):
    question: str
    chat_history: list[ChatMessage] = []


# ==================================================
# 6. Configuration
# ==================================================

DOCUMENTS_PATH = "documents"
HASH_PATH = "documents_hash.txt"
CHROMA_PATH = "./chroma_db"


# ==================================================
# 7. Create fingerprint for all documents
# ==================================================

def get_documents_hash():

    hash_object = hashlib.md5()

    document_files = sorted(
        Path(DOCUMENTS_PATH).glob("*.txt")
    )

    for file_path in document_files:

        hash_object.update(
            file_path.name.encode("utf-8")
        )

        with open(file_path, "rb") as file:
            hash_object.update(file.read())

    return hash_object.hexdigest()


# ==================================================
# 8. Load all documents
# ==================================================

def load_documents():

    documents = []

    document_files = sorted(
        Path(DOCUMENTS_PATH).glob("*.txt")
    )

    for file_path in document_files:

        print(
            f"Loading document: {file_path.name}"
        )

        with open(
            file_path,
            "r",
            encoding="utf-8"
        ) as file:

            text = file.read()

        document = Document(
            page_content=text,
            metadata={
                "source": file_path.name
            }
        )

        documents.append(document)

    return documents


# ==================================================
# 9. Create or load Vector DB
# ==================================================

def create_vector_db():

    current_hash = get_documents_hash()

    old_hash = None

    if os.path.exists(HASH_PATH):

        with open(
            HASH_PATH,
            "r"
        ) as file:

            old_hash = file.read()

    document_changed = current_hash != old_hash

    embeddings = OpenAIEmbeddings()


    # ------------------------------------------------
    # Documents changed OR first run
    # ------------------------------------------------

    if document_changed:

        print(
            "Documents changed or Vector DB is new."
        )

        print(
            "Creating Vector DB..."
        )

        documents = load_documents()

        splitter = RecursiveCharacterTextSplitter(
            chunk_size=200,
            chunk_overlap=20
        )

        chunks = splitter.split_documents(
            documents
        )

        print(
            f"Created {len(chunks)} chunks."
        )

        vector_db = Chroma(
            collection_name="hr_policy",
            embedding_function=embeddings,
            persist_directory=CHROMA_PATH
        )

        existing_data = vector_db.get()

        if len(existing_data["ids"]) > 0:

            vector_db.delete(
                ids=existing_data["ids"]
            )

        vector_db.add_documents(
            chunks
        )

        with open(
            HASH_PATH,
            "w"
        ) as file:

            file.write(current_hash)

        print(
            "Vector DB updated!"
        )


    # ------------------------------------------------
    # Documents unchanged
    # ------------------------------------------------

    else:

        print(
            "Documents have not changed."
        )

        print(
            "Loading existing Vector DB..."
        )

        vector_db = Chroma(
            collection_name="hr_policy",
            embedding_function=embeddings,
            persist_directory=CHROMA_PATH
        )

    return vector_db


# ==================================================
# 10. Create Vector DB
# ==================================================

vector_db = create_vector_db()


# ==================================================
# 11. Create LLM
# ==================================================

llm = ChatOpenAI(
    model="gpt-4o-mini",
    temperature=0
)


# ==================================================
# 12. Home endpoint
# ==================================================

@app.get("/")
def home():

    return {
        "message": "RAG backend is running!"
    }


# ==================================================
# 13. Convert chat history to text
# ==================================================

def format_chat_history(chat_history):

    if not chat_history:
        return "No previous conversation."

    return "\n".join(
        f"{message.role}: {message.content}"
        for message in chat_history
    )


# ==================================================
# 14. Rewrite question using conversation history
# ==================================================

def rewrite_question(
    question,
    chat_history
):

    if not chat_history:

        return question

    history_text = format_chat_history(
        chat_history
    )

    rewrite_prompt = f"""
You are helping a company HR assistant
search its HR knowledge base.

Rewrite the user's current question into
a clear, standalone search query.

Use the conversation history to understand
what the user is referring to.

Do NOT answer the question.

Return ONLY the rewritten search query.

Conversation history:

{history_text}

Current question:

{question}
"""

    response = llm.invoke(
        rewrite_prompt
    )

    return response.content.strip()


# ==================================================
# 15. RAG endpoint
# ==================================================

@app.post("/ask")
def ask_question(
    request: QuestionRequest
):

    question = request.question

    # ==================================================
    # Conversation history
    # ==================================================

    chat_history_text = format_chat_history(
        request.chat_history
    )


    # ==================================================
    # Query rewriting
    # ==================================================

    search_query = rewrite_question(
        question,
        request.chat_history
    )

    print("\n--- Query Rewriting ---")

    print(
        f"Original question: {question}"
    )

    print(
        f"Search query: {search_query}"
    )


    # ==================================================
    # R = RETRIEVAL
    # ==================================================

    results_with_scores = (
        vector_db.similarity_search_with_relevance_scores(
            search_query,
            k=3
        )
    )


    print("\n--- Retrieval Results ---")


    for document, score in results_with_scores:

        print(
            f"Source: {document.metadata.get('source')}"
        )

        print(
            f"Score: {score:.4f}"
        )

        print(
            f"Content: {document.page_content}"
        )

        print(
            "-------------------------"
        )


    # ==================================================
    # Extract documents
    # ==================================================

    results = [
        document
        for document, score in results_with_scores
    ]


    # ==================================================
    # Create context
    # ==================================================

    context = "\n\n".join(
        result.page_content
        for result in results
    )


    # ==================================================
    # Get sources
    # ==================================================

    sources = list(
        dict.fromkeys(
            result.metadata.get(
                "source",
                "Unknown"
            )
            for result in results
        )
    )


    # ==================================================
    # A = AUGMENTATION
    # ==================================================

    prompt = f"""
You are a company HR assistant.

Answer the user's current question using ONLY
the information provided in the retrieved HR context.

Use the conversation history to understand
references such as "it", "they", "this",
"that", or "my family".

If the answer is not present in the retrieved
HR context, say:

"I don't know based on the HR policy."

Conversation history:

{chat_history_text}

Retrieved HR context:

{context}

Current question:

{question}
"""


    # ==================================================
    # G = GENERATION
    # ==================================================

    response = llm.invoke(
        prompt
    )


    # ==================================================
    # Return response
    # ==================================================

    return {
        "question": question,
        "answer": response.content,
        "sources": sources,
        "search_query": search_query
    }