
# import hashlib
# import os
# from pathlib import Path

# from dotenv import load_dotenv
# from fastapi import FastAPI
# from fastapi.middleware.cors import CORSMiddleware
# from pydantic import BaseModel

# from langchain_openai import OpenAIEmbeddings, ChatOpenAI
# from langchain_chroma import Chroma
# from langchain_text_splitters import RecursiveCharacterTextSplitter


# # ==================================================
# # 1. Load environment variables
# # ==================================================

# load_dotenv()


# # ==================================================
# # 2. Create FastAPI application
# # ==================================================

# app = FastAPI()


# # ==================================================
# # 3. Allow React frontend to call the backend
# # ==================================================

# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["http://localhost:5173"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )


# # ==================================================
# # 4. Request model
# # ==================================================

# class QuestionRequest(BaseModel):
#     question: str


# # ==================================================
# # 5. Configuration
# # ==================================================

# DOCUMENTS_PATH = "documents"
# HASH_PATH = "documents_hash.txt"
# CHROMA_PATH = "./chroma_db"


# # ==================================================
# # 6. Create a fingerprint for all documents
# # ==================================================

# def get_documents_hash():

#     hash_object = hashlib.md5()

#     document_files = sorted(
#         Path(DOCUMENTS_PATH).glob("*.txt")
#     )

#     for file_path in document_files:

#         hash_object.update(
#             file_path.name.encode("utf-8")
#         )

#         with open(
#             file_path,
#             "rb"
#         ) as file:

#             hash_object.update(
#                 file.read()
#             )

#     return hash_object.hexdigest()


# # ==================================================
# # 7. Load all documents
# # ==================================================

# def load_documents():

#     documents = []

#     document_files = sorted(
#         Path(DOCUMENTS_PATH).glob("*.txt")
#     )

#     for file_path in document_files:

#         print(
#             f"Loading document: {file_path.name}"
#         )

#         with open(
#             file_path,
#             "r",
#             encoding="utf-8"
#         ) as file:

#             text = file.read()

#         # Add filename as metadata
#         from langchain_core.documents import Document

#         document = Document(
#             page_content=text,
#             metadata={
#                 "source": file_path.name
#             }
#         )

#         documents.append(document)

#     return documents


# # ==================================================
# # 8. Create or load Vector DB
# # ==================================================

# def create_vector_db():

#     current_hash = get_documents_hash()

#     old_hash = None

#     if os.path.exists(HASH_PATH):

#         with open(
#             HASH_PATH,
#             "r"
#         ) as file:

#             old_hash = file.read()


#     document_changed = current_hash != old_hash


#     embeddings = OpenAIEmbeddings()


#     # ------------------------------------------------
#     # Documents changed or first run
#     # ------------------------------------------------

#     if document_changed:

#         print(
#             "Documents changed or Vector DB is new."
#         )

#         print(
#             "Creating Vector DB..."
#         )


#         # Load documents
#         documents = load_documents()


#         # Split documents
#         splitter = RecursiveCharacterTextSplitter(
#             chunk_size=200,
#             chunk_overlap=20
#         )


#         chunks = splitter.split_documents(
#             documents
#         )


#         print(
#             f"Created {len(chunks)} chunks."
#         )


#         # Connect to Chroma
#         vector_db = Chroma(
#             collection_name="hr_policy",
#             embedding_function=embeddings,
#             persist_directory=CHROMA_PATH
#         )


#         # Remove old documents
#         existing_data = vector_db.get()


#         if len(existing_data["ids"]) > 0:

#             vector_db.delete(
#                 ids=existing_data["ids"]
#             )


#         # Add new documents
#         vector_db.add_documents(
#             chunks
#         )


#         # Save new hash
#         with open(
#             HASH_PATH,
#             "w"
#         ) as file:

#             file.write(
#                 current_hash
#             )


#         print(
#             "Vector DB updated!"
#         )


#     # ------------------------------------------------
#     # Documents unchanged
#     # ------------------------------------------------

#     else:

#         print(
#             "Documents have not changed."
#         )

#         print(
#             "Loading existing Vector DB..."
#         )


#         vector_db = Chroma(
#             collection_name="hr_policy",
#             embedding_function=embeddings,
#             persist_directory=CHROMA_PATH
#         )


#     return vector_db


# # ==================================================
# # 9. Create Vector DB
# # ==================================================

# vector_db = create_vector_db()


# # ==================================================
# # 10. Create LLM
# # ==================================================

# llm = ChatOpenAI(
#     model="gpt-4o-mini",
#     temperature=0
# )


# # ==================================================
# # 11. Home endpoint
# # ==================================================

# @app.get("/")
# def home():

#     return {
#         "message": "RAG backend is running!"
#     }


# # ==================================================
# # 12. RAG endpoint
# # ==================================================

# @app.post("/ask")
# def ask_question(
#     request: QuestionRequest
# ):

#     question = request.question


#     # ------------------------------------------------
#     # R = RETRIEVAL
#     # ------------------------------------------------

#     results = vector_db.similarity_search(
#         question,
#         k=3
#     )


#     # ------------------------------------------------
#     # Get context
#     # ------------------------------------------------

#     context = "\n\n".join(
#         result.page_content
#         for result in results
#     )


#     # ------------------------------------------------
#     # Get sources
#     # ------------------------------------------------

#     sources = list(
#         set(
#             result.metadata.get(
#                 "source",
#                 "Unknown"
#             )
#             for result in results
#         )
#     )


#     # ------------------------------------------------
#     # A = AUGMENTATION
#     # ------------------------------------------------

#     prompt = f"""
# You are a company HR assistant.

# Answer the user's question using ONLY
# the information provided in the context.

# If the answer is not present in the context,
# say:

# "I don't know based on the HR policy."

# Context:

# {context}

# Question:

# {question}
# """


#     # ------------------------------------------------
#     # G = GENERATION
#     # ------------------------------------------------

#     response = llm.invoke(
#         prompt
#     )


#     # ------------------------------------------------
#     # Return answer
#     # ------------------------------------------------

#     return {
#         "question": question,
#         "answer": response.content,
#         "sources": sources
#     }


import hashlib
import os
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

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
# 3. Allow React frontend to call the backend
# ==================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==================================================
# 4. Request model
# ==================================================

class QuestionRequest(BaseModel):
    question: str


# ==================================================
# 5. Configuration
# ==================================================

DOCUMENTS_PATH = "documents"
HASH_PATH = "documents_hash.txt"
CHROMA_PATH = "./chroma_db"


# ==================================================
# 6. Create fingerprint for all documents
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

        with open(
            file_path,
            "rb"
        ) as file:

            hash_object.update(
                file.read()
            )

    return hash_object.hexdigest()


# ==================================================
# 7. Load all documents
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

        from langchain_core.documents import Document

        document = Document(
            page_content=text,
            metadata={
                "source": file_path.name
            }
        )

        documents.append(document)

    return documents


# ==================================================
# 8. Create or load Vector DB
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


        # Load documents
        documents = load_documents()


        # Split documents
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


        # Connect to Chroma
        vector_db = Chroma(
            collection_name="hr_policy",
            embedding_function=embeddings,
            persist_directory=CHROMA_PATH
        )


        # Remove old documents
        existing_data = vector_db.get()


        if len(existing_data["ids"]) > 0:

            vector_db.delete(
                ids=existing_data["ids"]
            )


        # Add new documents
        vector_db.add_documents(
            chunks
        )


        # Save new hash
        with open(
            HASH_PATH,
            "w"
        ) as file:

            file.write(
                current_hash
            )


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
# 9. Create Vector DB
# ==================================================

vector_db = create_vector_db()


# ==================================================
# 10. Create LLM
# ==================================================

llm = ChatOpenAI(
    model="gpt-4o-mini",
    temperature=0
)


# ==================================================
# 11. Home endpoint
# ==================================================

@app.get("/")
def home():

    return {
        "message": "RAG backend is running!"
    }


# ==================================================
# 12. RAG endpoint
# ==================================================

@app.post("/ask")
def ask_question(
    request: QuestionRequest
):

    question = request.question


    # ==================================================
    # R = RETRIEVAL
    # ==================================================

    results_with_scores = (
        vector_db.similarity_search_with_relevance_scores(
            question,
            k=3
        )
    )


    # ==================================================
    # Print retrieval results
    # ==================================================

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

Answer the user's question using ONLY
the information provided in the context.

If the answer is not present in the context,
say:

"I don't know based on the HR policy."

Context:

{context}

Question:

{question}
"""


    # ==================================================
    # G = GENERATION
    # ==================================================

    response = llm.invoke(
        prompt
    )


    # ==================================================
    # Return response to React
    # ==================================================

    return {
        "question": question,
        "answer": response.content,
        "sources": sources
    }