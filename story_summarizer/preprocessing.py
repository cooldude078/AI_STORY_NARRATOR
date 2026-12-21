
import re
import unicodedata



CHAPTER_PATTERN = re.compile(
    r"^(?:"
    r"(?P<label>chapter|chap\.?|part|book)\s+"
    r"(?P<number>\d+|[ivxlcdm]+|one|two|three|four|five|six|seven|eight|nine|ten)"
    r"(?:\s*[:.\-–—]\s*|\s+)?"
    r"(?P<title>.*)"
    r"|"
    r"(?P<plain_number>\d{1,2})[.)]\s+"
    r"(?P<plain_title>.+)"
    r")$",
    re.IGNORECASE
)



def detect_chapter_heading(line):

    # Remove unnecessary whitespace
    line = line.strip()

    # Match the line against our chapter pattern
    match = CHAPTER_PATTERN.match(line)

    # If a heading is found
    if match:

        # Handle traditional headings and numbered headings
        number = (
            match.group("number")
            or match.group("plain_number")
        )

        label = match.group("label") or "Section"

        return {
            "label": label,
            "number": number,
            "title": line
        }

    # Otherwise, return None
    return None



def process_document(extraction_result):

    pages = extraction_result["pages"]

    # Step 1: Clean every page
    cleaned_pages = []

    for page in pages:

        page_number = page["page_number"]

        page_text = clean_text(
            page["text"]
        )

        cleaned_pages.append({
            "page_number": page_number,
            "text": page_text
        })

    # Step 2: Initialize chapter storage
    chapters = []

    current_chapter = None

    # Store text appearing before the first chapter
    preamble = []

    # Step 3: Iterate through every page
    for page in cleaned_pages:

        page_number = page["page_number"]

        lines = page["text"].split("\n")

        for line in lines:

            heading = detect_chapter_heading(line)

            # Step 4: Check whether a chapter heading exists
            if heading:

                # Save the previous chapter
                if current_chapter is not None:

                    current_chapter["text"] = clean_text(
                        current_chapter["text"]
                    )

                    chapters.append(current_chapter)

                # Create a new chapter
                current_chapter = {
                    "chapter_number": heading["number"],
                    "title": heading["title"],
                    "start_page": page_number,
                    "end_page": page_number,
                    "text": ""
                }

            else:

                # Add text to the current chapter
                if current_chapter is not None:

                    current_chapter["text"] += line + "\n"

                    current_chapter["end_page"] = page_number

                # Otherwise, store introductory text
                elif line.strip():

                    preamble.append({
                        "page_number": page_number,
                        "text": line
                    })

    # Step 5: Save the final chapter
    if current_chapter is not None:

        current_chapter["text"] = clean_text(
            current_chapter["text"]
        )

        chapters.append(current_chapter)

    # Step 6: Handle documents without chapter headings
    has_chapter_headings = len(chapters) > 0

    if not has_chapter_headings:

        full_story = "\n\n".join(
            page["text"] for page in cleaned_pages
        )

        if full_story.strip():

            chapters.append({
                "chapter_number": None,
                "title": "Full Story",
                "start_page": cleaned_pages[0]["page_number"],
                "end_page": cleaned_pages[-1]["page_number"],
                "text": full_story
            })

    else:

        # Preserve introductory content before Chapter 1
        preamble_text = clean_text(
            "\n".join(item["text"] for item in preamble)
        )

        if preamble_text:

            chapters.insert(0, {
                "chapter_number": None,
                "title": "Introduction / Front Matter",
                "start_page": preamble[0]["page_number"],
                "end_page": preamble[-1]["page_number"],
                "text": preamble_text
            })

    # Step 7: Combine all cleaned pages
    full_text = "\n\n".join(
        page["text"] for page in cleaned_pages
    )

    # Step 8: Return processed document
    return {
        "full_text": full_text,
        "pages": cleaned_pages,
        "chapters": chapters,
        "total_pages": extraction_result["total_pages"],
        "metadata": extraction_result["metadata"],
        "has_chapter_headings": has_chapter_headings
    }



def clean_text(text):

    # Normalize Unicode characters
    text = unicodedata.normalize("NFKC", text)

    # Remove null characters
    text = text.replace("\x00", "")

    # Normalize line endings
    text = text.replace("\r\n", "\n")
    text = text.replace("\r", "\n")

    # Clean individual lines
    cleaned_lines = []

    for line in text.split("\n"):

        # Replace multiple spaces and tabs with one space
        line = re.sub(r"[ \t]+", " ", line)

        # Remove leading and trailing whitespace
        line = line.strip()

        cleaned_lines.append(line)

    # Reconstruct the text
    text = "\n".join(cleaned_lines)

    # Remove excessive blank lines
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()
