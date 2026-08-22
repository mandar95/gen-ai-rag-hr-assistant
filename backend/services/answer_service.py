from services.llm_service import llm


def generate_answer(
    question,
    documents,
    chat_history_text
):

    # ==================================================
    # Create context
    # ==================================================


    context = "\n\n".join(
        document.page_content
        for document in documents
    )

    # ==================================================
    # A = AUGMENTATION
    # ==================================================

    answer_prompt = f"""
You are an HR assistant.

Answer the user's question using ONLY
the provided HR policy context.

If the answer is not available in the context,
say:

"I don't know based on the HR policy."

Do not make up information.

Conversation history:

{chat_history_text}

HR Policy Context:

{context}

User Question:

{question}

Answer clearly and concisely.
"""

    # ==================================================
    # G = GENERATION
    # ==================================================

    response = llm.invoke(
        answer_prompt
    )

    return response.content.strip()