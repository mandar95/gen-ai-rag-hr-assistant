from services.llm_service import llm


def format_chat_history(chat_history):

    if not chat_history:
        return "No previous conversation."

    return "\n".join(
        f"{message.role}: {message.content}"
        for message in chat_history
    )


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