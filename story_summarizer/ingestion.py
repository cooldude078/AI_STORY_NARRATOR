import pymupdf

def extract_pdf_content(pdf_bytes):

    #Open the PDF from uploaded bytes

    pdf_document = pymupdf.open(
        stream = pdf_bytes,
        filetype= "pdf"
    )

    # Check whether the pdf is encrypted or not 

    if pdf_document.is_encrypted:
        pdf_document.close()
        raise ValueError("Password Protected PDF documents are not supported yet")


    #Store the extracted content from page

    pages = []

    #Extract text from every page

    for page_number, page in enumerate(pdf_document):

        # Extract  text from the current page

        page_text = page.get_text("text").strip()

        # Store page information

        pages.append({
            "page_number" : page_number + 1,
            "text"        : page_text
        })


    # Get PDF metadata

    metadata = pdf_document.metadata

    # Get total number of pages

    total_pages = len(pdf_document)

    # Combine text from all pages 

    full_text = "\n\n".join(
        page['text'] for page in pages
    )

    # Check whether text was  extracted 

    if not full_text.strip():
        raise ValueError(
            "No readable text found  in this PDF. "
            "It may be a Scanned document "
        )


    # Return Extracted information

    return {
     "full_text":full_text,
     "pages" : pages,
     "total_pages" : total_pages,
     "metadata" : metadata
    }