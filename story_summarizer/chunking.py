
from langchain_text_splitters import RecursiveCharacterTextSplitter


def create_text_chunks(processed_result):

    # Step 1: Configure the text splitter
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=600,
        chunk_overlap=100,
        length_function=len,
        separators=[
            "\n\n",
            "\n",
            ". ",
            " ",
            ""
        ]
    )

    # Step 2: Initialize storage OUTSIDE the loops
    all_chunks = []

    # Step 3: Iterate through every section
    for chapter in processed_result["chapters"]:

        chapter_text = chapter["text"]

        # Skip empty sections
        if not chapter_text.strip():
            continue

        # Step 4: Split the current section
        split_texts = text_splitter.split_text(
            chapter_text
        )

        total_chunks = len(split_texts)

        # Step 5: Iterate through ALL chunks
        for index, chunk_text in enumerate(split_texts):

            chunk = {
                "chunk_id": f"chunk_{len(all_chunks) + 1}",

                "text": chunk_text,

                "metadata": {
                    "section_title": chapter["title"],

                    "section_number": chapter["chapter_number"],

                    "start_page": chapter["start_page"],

                    "end_page": chapter["end_page"],

                    "chunk_index": index + 1,

                    "total_chunks_in_section": total_chunks
                }
            }

            # Add every chunk to the final list
            all_chunks.append(chunk)

    # Step 6: Return AFTER BOTH LOOPS FINISH
    return {
        "chunks": all_chunks,
        "total_chunks": len(all_chunks)
    }
