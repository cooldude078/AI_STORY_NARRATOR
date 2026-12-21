
def retrieve_relevant_chunks(
    vector_store,
    question,
    k=5
):

    if not question.strip():
        return []

    results = vector_store.similarity_search_with_relevance_scores(
        question,
        k=k
    )

    retrieved_chunks = []

    for document, score in results:

        retrieved_chunks.append({
            "text": document.page_content,
            "metadata": document.metadata,
            "relevance_score": float(score)
        })

    return retrieved_chunks
