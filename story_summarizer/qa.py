
import os
from functools import lru_cache

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

load_dotenv()


# --------------------------------------------------
# 1. Initialize OpenAI LLM
# --------------------------------------------------

@lru_cache(maxsize=1)
def get_llm():

    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        raise ValueError(
            "OPENAI_API_KEY is missing. "
            "Please configure it in your .env file."
        )

    model_name = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")

    llm = ChatOpenAI(
        model=model_name,
        api_key=api_key,
        use_responses_api=True
    )

    return llm


# --------------------------------------------------
# 2. Normalize LLM Response
# --------------------------------------------------

def extract_response_text(response):

    content = response.content

    # Case 1: Response is already a string
    if isinstance(content, str):
        return content.strip()

    # Case 2: Response is a list of content blocks
    if isinstance(content, list):

        text_parts = []

        for block in content:

            if isinstance(block, str):
                text_parts.append(block)

            elif isinstance(block, dict):

                if block.get("type") == "text":
                    text_parts.append(block.get("text", ""))

                elif "text" in block:
                    text_parts.append(str(block["text"]))

        return "\n".join(text_parts).strip()

    # Case 3: Unexpected response format
    return str(content).strip()


# --------------------------------------------------
# 3. Format Conversation History
# --------------------------------------------------

def format_chat_history(chat_history):

    if not chat_history:
        return "No previous conversation."

    formatted_history = []

    for item in chat_history[-5:]:

        formatted_history.append(
            f"User: {item['question']}\n"
            f"Assistant: {item.get('answer', '')}"
        )

    return "\n\n".join(formatted_history)


# --------------------------------------------------
# 4. Rewrite Follow-up Questions
# --------------------------------------------------

def rewrite_question(question, chat_history):

    if not chat_history:
        return question

    history = format_chat_history(chat_history)

    prompt = f"""
You are a question contextualization assistant.

Convert the user's latest question into a standalone
question using the conversation history.

Conversation history:
{history}

Latest user question:
{question}

Instructions:
1. Preserve the original meaning.
2. Resolve references such as he, she, it, they, and that.
3. Do not answer the question.
4. Do not invent information.
5. Return only the rewritten question.

Standalone question:
"""

    response = get_llm().invoke(prompt)

    return extract_response_text(response)


# --------------------------------------------------
# 5. Generate Story Answer
# --------------------------------------------------

def generate_story_answer(
    question,
    search_question,
    passages,
    chat_history
):

    if not passages:
        return (
            "I couldn't find enough relevant information "
            "in the uploaded story to answer this question."
        )

    context_parts = []

    for index, passage in enumerate(passages):

        section = passage["metadata"].get(
            "section_title", "Unknown section"
        )

        chunk_id = passage["metadata"].get(
            "chunk_id", "Unknown chunk"
        )

        context_parts.append(
            f"""
Passage {index + 1}
Section: {section}
Chunk ID: {chunk_id}

{passage['text']}
"""
        )

    context = "\n\n".join(context_parts)

    history = format_chat_history(chat_history)

    prompt = f"""
You are an AI assistant that answers questions
about an uploaded novel or story.

Answer using ONLY the retrieved story passages.

Previous conversation:
{history}

Original user question:
{question}

Contextualized search question:
{search_question}

Retrieved story passages:
{context}

Instructions:
1. Read all retrieved passages carefully.
2. Answer the original question directly.
3. Use only information supported by the passages.
4. Never invent characters, events, or locations.
5. If the passages do not contain enough information,
   clearly say so.
6. Use simple, natural language.
7. Avoid repeating entire passages.
8. Mention the relevant section when possible.

Final Answer:
"""

    response = get_llm().invoke(prompt)

    return extract_response_text(response)
