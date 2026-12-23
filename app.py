
import streamlit as st
import hashlib
import json

from story_summarizer.ingestion import extract_pdf_content
from story_summarizer.preprocessing import process_document
from story_summarizer.chunking import create_text_chunks
from story_summarizer.vector_store import create_vector_store
from story_summarizer.retrieval import retrieve_relevant_chunks
from story_summarizer.summarization import summarize_story

from story_summarizer.qa import (
    rewrite_question,
    generate_story_answer
)


# ==================================================
# 1. PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="AI Story Summarizer",
    page_icon="📚",
    layout="wide"
)

st.title("📚 AI Story Summarizer")

st.write(
    "Upload your favourite novel or story, "
    "process it, and explore its content using AI."
)


# ==================================================
# 2. INITIALIZE SESSION STATE
# ==================================================

if "search_history" not in st.session_state:
    st.session_state.search_history = []

if "processed_result" not in st.session_state:
    st.session_state.processed_result = None

if "chunk_result" not in st.session_state:
    st.session_state.chunk_result = None

if "vector_store" not in st.session_state:
    st.session_state.vector_store = None

if "processed_file_hash" not in st.session_state:
    st.session_state.processed_file_hash = None

if "summary_result" not in st.session_state:
    st.session_state.summary_result = None


# ==================================================
# 3. PDF UPLOAD
# ==================================================

uploaded_file = st.file_uploader(
    "Upload your novel or story (PDF)",
    type=["pdf"]
)


if uploaded_file is not None:

    pdf_bytes = uploaded_file.getvalue()
    file_hash = hashlib.sha256(pdf_bytes).hexdigest()

    st.success(f"Uploaded: {uploaded_file.name}")

    # Reset old document data if a different PDF is uploaded
    if (
        st.session_state.processed_file_hash is not None
        and st.session_state.processed_file_hash != file_hash
    ):

        st.session_state.processed_result = None
        st.session_state.chunk_result = None
        st.session_state.vector_store = None
        st.session_state.processed_file_hash = None
        st.session_state.search_history = []
        st.session_state.summary_result = None

    # ==================================================
    # 4. PROCESS PDF
    # ==================================================

    if st.button("Process PDF", type="primary"):

        try:

            with st.spinner("Extracting PDF content..."):

                extraction_result = extract_pdf_content(pdf_bytes)

            with st.spinner("Cleaning and detecting sections..."):

                processed_result = process_document(
                    extraction_result
                )

            with st.spinner("Creating text chunks..."):

                chunk_result = create_text_chunks(
                    processed_result
                )

            if not chunk_result["chunks"]:

                raise ValueError(
                    "No text chunks were created. "
                    "Please check your PDF."
                )

            with st.spinner(
                "Generating embeddings and creating ChromaDB..."
            ):

                vector_store = create_vector_store(
                    chunk_result
                )

            # Verify database storage
            stored_data = vector_store.get()

            if (
                len(stored_data["ids"])
                != chunk_result["total_chunks"]
            ):

                raise ValueError(
                    "The number of stored documents "
                    "does not match the generated chunks."
                )

            # Save results in session state
            st.session_state.processed_result = processed_result
            st.session_state.chunk_result = chunk_result
            st.session_state.vector_store = vector_store
            st.session_state.processed_file_hash = file_hash

            # Clear previous conversation and summary
            st.session_state.search_history = []
            st.session_state.summary_result = None

            st.success(
                "Your story has been processed successfully!"
            )

        except Exception as e:

            st.error(f"Processing failed: {e}")


# ==================================================
# 5. DISPLAY PROCESSED DOCUMENT
# ==================================================

if (
    uploaded_file is not None
    and st.session_state.processed_file_hash
        == hashlib.sha256(uploaded_file.getvalue()).hexdigest()
    and st.session_state.vector_store is not None
):

    processed_result = st.session_state.processed_result
    chunk_result = st.session_state.chunk_result
    vector_store = st.session_state.vector_store

    # ==================================================
    # 6. DOCUMENT INFORMATION
    # ==================================================

    st.divider()

    st.subheader("📄 Document Information")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Pages",
        processed_result["total_pages"]
    )

    col2.metric(
        "Total Sections",
        len(processed_result["chapters"])
    )

    col3.metric(
        "Total Chunks",
        chunk_result["total_chunks"]
    )

    # ==================================================
    # 7. STORY SECTIONS
    # ==================================================

    with st.expander("View Story Sections"):

        for chapter in processed_result["chapters"]:

            st.markdown(f"### {chapter['title']}")

            st.caption(
                f"Pages {chapter['start_page']} "
                f"to {chapter['end_page']}"
            )

            st.write(chapter["text"])

            st.divider()

    # ==================================================
    # 8. TECHNICAL CHUNKING DETAILS
    # ==================================================

    with st.expander("View Technical Chunking Details"):

        st.write(
            "These are the smaller text passages "
            "stored in your vector database."
        )

        for chunk in chunk_result["chunks"]:

            metadata = chunk["metadata"]

            st.markdown(f"**{chunk['chunk_id']}**")

            st.caption(
                f"Section: {metadata['section_title']} | "
                f"Chunk: {metadata['chunk_index']} of "
                f"{metadata['total_chunks_in_section']}"
            )

            st.write(chunk["text"])

            st.divider()

    # ==================================================
    # 9. VECTOR DATABASE INFORMATION
    # ==================================================

    st.subheader("🗄️ Vector Database")

    total_documents = len(
        vector_store.get()["ids"]
    )

    st.success("ChromaDB is ready!")

    st.metric(
        "Stored Documents",
        total_documents
    )

    # ==================================================
    # 10. STORY SUMMARIZATION (PHASE 7)
    # ==================================================

    st.divider()

    st.header("📖 Story Summarization")

    st.write(
        "Generate a complete summary of your uploaded story "
        "or explore individual chapter summaries."
    )

    if st.button(
        "Generate Story Summary",
        key="generate_summary"
    ):

        try:

            with st.spinner(
                "Reading and summarizing your story... "
                "Please wait."
            ):

                summary_result = summarize_story(
                    st.session_state.processed_result
                )

                st.session_state.summary_result = summary_result

            st.success(
                "Story summary generated successfully!"
            )

        except Exception as e:

            st.error(
                f"Unable to generate summary: {e}"
            )

    # Display summary if available
    if st.session_state.summary_result is not None:

        result = st.session_state.summary_result

        st.subheader("🌟 Complete Story Summary")

        st.write(result["overall_summary"])

        st.divider()

        st.subheader("📚 Chapter-wise Summaries")

        for index, chapter in enumerate(
            result["chapter_summaries"],
            start=1
        ):

            with st.expander(
                f"{index}. {chapter['chapter_title']}"
            ):

                st.write(chapter["summary"])

                st.caption(
                    f"Chunks processed: {chapter['total_chunks']}"
                )

        st.divider()

        st.caption(
            f"Sections summarized: {result['total_sections']} | "
            f"Total chunks summarized: {result['total_chunks']}"
        )

        # Download the summary as a text file
        summary_text = (
            "COMPLETE STORY SUMMARY\n\n"
            + result["overall_summary"]
            + "\n\n\nCHAPTER-WISE SUMMARIES\n\n"
        )

        for index, chapter in enumerate(
            result["chapter_summaries"],
            start=1
        ):

            summary_text += (
                f"\n{index}. {chapter['chapter_title']}\n\n"
                f"{chapter['summary']}\n\n"
            )

        st.download_button(
            label="Download Story Summary",
            data=summary_text,
            file_name="story_summary.txt",
            mime="text/plain",
            key="download_summary"
        )

    # ==================================================
    # 11. OPENAI POWERED QUESTION ANSWERING
    # ==================================================

    st.divider()

    st.subheader("🤖 AI Story Assistant")

    st.write(
        "Ask questions about your uploaded story "
        "and receive AI-generated answers."
    )

    # ==============================================
    # QUESTION INPUT
    # ==============================================

    with st.form(
        "story_question_form",
        clear_on_submit=True
    ):

        question = st.text_input(
            "Ask your question",
            placeholder="Who was Arun?"
        )

        submit_question = st.form_submit_button(
            "Ask AI"
        )

    # ==============================================
    # PROCESS NEW QUESTION
    # ==============================================

    if submit_question:

        if not question.strip():

            st.warning("Please enter a question.")

        else:

            try:

                # Step 1: Understand the question
                with st.spinner(
                    "Understanding your question..."
                ):

                    standalone_question = rewrite_question(
                        question=question,
                        chat_history=st.session_state.search_history
                    )

                # Step 2: Retrieve relevant passages
                with st.spinner(
                    "Searching your story..."
                ):

                    retrieved_passages = retrieve_relevant_chunks(
                        vector_store=vector_store,
                        question=standalone_question,
                        k=5
                    )

                # Step 3: Generate answer using OpenAI
                with st.spinner(
                    "Generating your answer..."
                ):

                    answer = generate_story_answer(
                        question=question,
                        search_question=standalone_question,
                        passages=retrieved_passages,
                        chat_history=st.session_state.search_history
                    )

                # Step 4: Save conversation
                st.session_state.search_history.append({

                    "question": question,

                    "search_question": standalone_question,

                    "answer": answer,

                    "results": retrieved_passages

                })

            except Exception as e:

                st.error(
                    f"Unable to answer your question: {e}"
                )

    # ==============================================
    # DISPLAY CONVERSATION HISTORY
    # ==============================================

    if st.session_state.search_history:

        st.divider()

        st.subheader("💬 Conversation History")

        for conversation in reversed(
            st.session_state.search_history
        ):

            # User question
            st.markdown(
                f"**You:** {conversation['question']}"
            )

            # AI answer
            st.markdown("**AI Story Assistant:**")

            st.write(
                conversation.get(
                    "answer",
                    "No answer was generated."
                )
            )

            # Display retrieved evidence
            with st.expander(
                "View retrieved story passages"
            ):

                for index, passage in enumerate(
                    conversation.get("results", [])
                ):

                    st.markdown(
                        f"**Passage {index + 1}**"
                    )

                    st.write(passage["text"])

                    st.caption(
                        "Section: "
                        + str(
                            passage["metadata"].get(
                                "section_title",
                                "Unknown"
                            )
                        )
                    )

                    st.caption(
                        "Chunk ID: "
                        + str(
                            passage["metadata"].get(
                                "chunk_id",
                                "Unknown"
                            )
                        )
                    )

                    relevance_score = passage.get(
                        "relevance_score"
                    )

                    if relevance_score is not None:

                        st.caption(
                            "Relevance Score: "
                            + str(round(relevance_score, 4))
                        )

                    st.divider()

        # Clear conversation
        if st.button("Clear Conversation"):

            st.session_state.search_history = []

            st.rerun()

    # ==================================================
    # 12. DOWNLOAD CHUNKS
    # ==================================================

    chunks_json = json.dumps(
        chunk_result,
        indent=4,
        ensure_ascii=False
    )

    st.download_button(
        label="Download Chunks JSON",
        data=chunks_json,
        file_name="story_chunks.json",
        mime="application/json"
    )

else:

    st.info(
        "Upload a PDF and click Process PDF to "
        "start exploring your story."
    )
