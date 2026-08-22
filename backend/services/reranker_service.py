from services.llm_service import llm


def rerank_documents(question, documents):

    if not documents:
        return []

    document_text = "\n\n".join(
        f"""
DOCUMENT {index + 1}
SOURCE: {document.metadata.get('source')}

CONTENT:
{document.page_content}
"""
        for index, document in enumerate(documents)
    )

    rerank_prompt = f"""
You are a strict document relevance evaluator for an HR assistant.

User question:
{question}

Documents:

{document_text}

Your task is to select ALL documents that should be given
to the final answer generator.

Select a document if it:

1. Directly answers the user's question, OR
2. Provides an important rule, condition, exception,
   restriction, or supporting detail related to the answer.

Do NOT select a document merely because it contains
similar words.

For example, if the question asks about a company's
work-from-home policy, information about:
- working from home
- informing the manager
- situations where employees may need to work
  from the office

should all be considered useful.

Return ONLY the document numbers, ordered from most
important to least important.

If no document is useful, return nothing.

Example:
1, 2

Do not explain your answer.
"""

    response = llm.invoke(
        rerank_prompt
    )

    result = response.content.strip()

    print("\n--- RERANKING ---")
    print(f"Question: {question}")
    print(f"Reranker result: {result}")

    try:

        indexes = [
            int(number.strip())
            for number in result.split(",")
            if number.strip().isdigit()
        ]

        reranked_documents = [
            documents[index - 1]
            for index in indexes
            if 1 <= index <= len(documents)
        ]

        return reranked_documents

    except Exception:

        print(
            "Reranking failed. Using original results."
        )

        return documents