from config import (
    DOCUMENTS_PATH,
    HASH_PATH,
    CHROMA_PATH,
    TOP_K,
)

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from models.schemas import QuestionRequest
from services.vector_service import create_vector_db
from services.query_service import (
    format_chat_history,
    rewrite_question,
)
from services.reranker_service import rerank_documents
from services.answer_service import generate_answer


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
# 10. Create Vector DB
# ==================================================

vector_db = create_vector_db(
    DOCUMENTS_PATH,
    HASH_PATH,
    CHROMA_PATH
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
            k=TOP_K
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

    results = rerank_documents(
    question,
    results
)

    if not results:

     return {
        "question": question,
        "answer": "I don't know based on the HR policy.",
        "sources": [],
        "search_query": search_query
    }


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
    # Get source details
    # ==================================================

    source_details = [
      {
        "source": result.metadata.get(
            "source",
            "Unknown"
        ),
        "content": result.page_content
      }
      for result in results
    ]


    answer = generate_answer(
        question,
        results,
        chat_history_text
    )

    # ==================================================
    # Return response
    # ==================================================

    return {
        "question": question,
        "answer": answer,
        "sources": sources,
        "search_query": search_query,
        "source_details": source_details,
    }