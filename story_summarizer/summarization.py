
from langchain_text_splitters import RecursiveCharacterTextSplitter

from story_summarizer.qa import get_llm, extract_response_text


# --------------------------------------------------
# 1. Create a summarization-specific text splitter
# --------------------------------------------------

def split_story_text(text):

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=6000,
        chunk_overlap=500,
        length_function=len,
        separators=["\n\n", "\n", ". ", " ", ""]
    )

    return text_splitter.split_text(text)


# --------------------------------------------------
# 2. Summarize one text chunk (MAP)
# --------------------------------------------------

def summarize_chunk(text, section_title):

    prompt = f"""
You are an expert story summarization assistant.

Summarize the following part of a novel or story.

Section: {section_title}

Story text:
{text}

Instructions:
1. Identify the important events.
2. Preserve character names and relationships.
3. Explain what happens in chronological order.
4. Include important decisions, conflicts, and developments.
5. Do not invent information.
6. Do not add events that are not in the text.
7. Avoid unnecessary descriptions and repetition.
8. Write in clear, simple language.

Summary:
"""

    response = get_llm().invoke(prompt)

    return extract_response_text(response)


# --------------------------------------------------
# 3. Combine partial summaries (REDUCE)
# --------------------------------------------------

def combine_summaries(summaries, section_title):

    if not summaries:
        return ""

    if len(summaries) == 1:
        return summaries[0]

    combined_text = "\n\n".join(
        f"Part {index + 1}:\n{summary}"
        for index, summary in enumerate(summaries)
    )

    prompt = f"""
You are an expert story summarization assistant.

The following are partial summaries of:
{section_title}

Combine them into one coherent summary.

Partial summaries:
{combined_text}

Instructions:
1. Preserve the chronological order of events.
2. Retain important characters and relationships.
3. Combine related events.
4. Remove repeated information.
5. Preserve important conflicts and turning points.
6. Do not invent details.
7. Do not omit important story developments.
8. Use clear and natural language.

Combined summary:
"""

    response = get_llm().invoke(prompt)

    return extract_response_text(response)


# --------------------------------------------------
# 4. Reduce large lists of summaries safely
# --------------------------------------------------

def reduce_summaries(summaries, section_title, batch_size=8):

    current_summaries = summaries

    while len(current_summaries) > 1:

        next_summaries = []

        for index in range(0, len(current_summaries), batch_size):

            batch = current_summaries[index:index + batch_size]

            combined = combine_summaries(
                summaries=batch,
                section_title=section_title
            )

            next_summaries.append(combined)

        current_summaries = next_summaries

    return current_summaries[0] if current_summaries else ""


# --------------------------------------------------
# 5. Generate a summary for one chapter
# --------------------------------------------------

def summarize_chapter(chapter):

    chapter_title = chapter.get("title", "Untitled Section")
    chapter_text = chapter.get("text", "")

    if not chapter_text.strip():
        return {
            "chapter_title": chapter_title,
            "summary": "",
            "total_chunks": 0
        }

    chunks = split_story_text(chapter_text)

    partial_summaries = []

    for index, chunk in enumerate(chunks):

        print(
            f"Summarizing {chapter_title}: "
            f"chunk {index + 1}/{len(chunks)}"
        )

        summary = summarize_chunk(
            text=chunk,
            section_title=chapter_title
        )

        partial_summaries.append(summary)

    chapter_summary = reduce_summaries(
        summaries=partial_summaries,
        section_title=chapter_title
    )

    return {
        "chapter_title": chapter_title,
        "summary": chapter_summary,
        "total_chunks": len(chunks)
    }


# --------------------------------------------------
# 6. Generate the complete story summary
# --------------------------------------------------

def summarize_story(processed_result):

    chapters = processed_result.get("chapters", [])

    if not chapters:
        raise ValueError("No story sections were found.")

    chapter_summaries = []

    total_chunks = 0

    for chapter in chapters:

        result = summarize_chapter(chapter)

        if result["summary"]:
            chapter_summaries.append(result)

        total_chunks += result["total_chunks"]

    if not chapter_summaries:
        raise ValueError("The uploaded story contains no readable text.")

    summaries_for_reduction = [
        (
            f"Section: {item['chapter_title']}\n"
            f"{item['summary']}"
        )
        for item in chapter_summaries
    ]

    overall_summary = reduce_summaries(
        summaries=summaries_for_reduction,
        section_title="The Complete Story"
    )

    return {
        "overall_summary": overall_summary,
        "chapter_summaries": chapter_summaries,
        "total_sections": len(chapter_summaries),
        "total_chunks": total_chunks
    }
