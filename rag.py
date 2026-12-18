
import os
import shutil

from langchain_community.document_loaders import (
    PyPDFLoader,
    TextLoader
)

from langchain_text_splitters import (
    RecursiveCharacterTextSplitter
)

from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma


BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DOCS_DIR = os.path.join(
    BASE_DIR, "data", "knowledge_base"
)

VECTOR_DB_DIR = os.path.join(
    BASE_DIR, "data", "chroma_db"
)

COLLECTION_NAME = "campusiq_knowledge"


# Local embedding model
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2",
    model_kwargs={"device": "cpu"},
    encode_kwargs={"normalize_embeddings": True}
)


def load_documents():

    documents = []

    os.makedirs(DOCS_DIR, exist_ok=True)

    for filename in os.listdir(DOCS_DIR):

        filepath = os.path.join(DOCS_DIR, filename)

        if filename.lower().endswith(".pdf"):

            loader = PyPDFLoader(filepath)
            documents.extend(loader.load())

        elif filename.lower().endswith(".txt"):

            loader = TextLoader(
                filepath,
                encoding="utf-8"
            )

            documents.extend(loader.load())

    return documents


def ingest_documents():

    documents = load_documents()

    if not documents:
        return "No documents found."

    # Split documents into chunks
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=150
    )

    chunks = splitter.split_documents(documents)

    # Rebuild vector database
    if os.path.exists(VECTOR_DB_DIR):
        shutil.rmtree(VECTOR_DB_DIR)

    # Generate embeddings and store in ChromaDB
    Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        collection_name=COLLECTION_NAME,
        persist_directory=VECTOR_DB_DIR
    )

    return (
        f"Successfully indexed {len(documents)} documents "
        f"into {len(chunks)} chunks."
    )


def retrieve_documents(query, k=4):

    if not os.path.exists(VECTOR_DB_DIR):
        return []

    vector_db = Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=embeddings,
        persist_directory=VECTOR_DB_DIR
    )

    results = vector_db.similarity_search(
        query,
        k=k
    )

    retrieved = []

    for document in results:

        source = os.path.basename(
            document.metadata.get("source", "Unknown")
        )

        page = document.metadata.get("page")

        retrieved.append({
            "content": document.page_content,
            "source": source,
            "page": page
        })

    return retrieved


def format_retrieved_context(results):

    if not results:
        return "No relevant information found in the knowledge base."

    context = ""

    for i, item in enumerate(results, 1):

        page_info = ""

        if item["page"] is not None:
            page_info = f", Page {item['page'] + 1}"

        context += f"""
SOURCE {i}: {item['source']}{page_info}

CONTENT:
{item['content']}

-------------------------
"""

    return context
