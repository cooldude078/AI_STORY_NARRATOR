
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.documents import Document


# ------------------------------------------
# 1. Configuration
# ------------------------------------------

EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

PERSIST_DIRECTORY = "chroma_db"

COLLECTION_NAME = "story_collection"


# ------------------------------------------
# 2. Create Embedding Model
# ------------------------------------------

def create_embedding_model():

    embeddings = HuggingFaceEmbeddings(
        model_name=EMBEDDING_MODEL
    )

    return embeddings


# ------------------------------------------
# 3. Create Vector Store
# ------------------------------------------

def create_vector_store(chunk_result):

    # Step 1: Load embedding model
    embeddings = create_embedding_model()

    # Step 2: Initialize document and ID lists
    documents = []
    ids = []

    # Step 3: Process EVERY chunk
    for chunk in chunk_result["chunks"]:

        # Copy chunk metadata
        metadata = chunk["metadata"].copy()

        # Add unique chunk ID
        metadata["chunk_id"] = chunk["chunk_id"]

        # Remove unsupported None values
        metadata = {
            key: value
            for key, value in metadata.items()
            if value is not None
        }

        # Create LangChain Document
        document = Document(
            page_content=chunk["text"],
            metadata=metadata
        )

        # Add document INSIDE the loop
        documents.append(document)

        # Add corresponding ID INSIDE the loop
        ids.append(chunk["chunk_id"])

    # Step 4: Validate documents
    if not documents:
        raise ValueError(
            "No documents available to store in ChromaDB."
        )

    # Step 5: Check document and ID counts
    if len(documents) != len(ids):
        raise ValueError(
            "Document count and ID count do not match."
        )

    # Step 6: Delete the previous collection
    existing_store = Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=embeddings,
        persist_directory=PERSIST_DIRECTORY
    )

    existing_store.delete_collection()

    # Step 7: Create a fresh vector database
    vector_store = Chroma.from_documents(
        documents=documents,
        embedding=embeddings,
        collection_name=COLLECTION_NAME,
        persist_directory=PERSIST_DIRECTORY,
        ids=ids
    )

    return vector_store
