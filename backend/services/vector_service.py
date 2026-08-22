import os

from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma
from langchain_text_splitters import RecursiveCharacterTextSplitter

from services.document_service import (
    get_documents_hash,
    load_documents,
)


def create_vector_db(
    documents_path,
    hash_path,
    chroma_path
):

    current_hash = get_documents_hash(
        documents_path
    )

    old_hash = None

    if os.path.exists(hash_path):

        with open(
            hash_path,
            "r"
        ) as file:

            old_hash = file.read()

    document_changed = current_hash != old_hash

    embeddings = OpenAIEmbeddings()

    if document_changed:

        print(
            "Documents changed or Vector DB is new."
        )

        print(
            "Creating Vector DB..."
        )

        documents = load_documents(
            documents_path
        )

        splitter = RecursiveCharacterTextSplitter(
            chunk_size=200,
            chunk_overlap=20
        )

        chunks = splitter.split_documents(
            documents
        )

        print(
            f"Created {len(chunks)} chunks."
        )

        vector_db = Chroma(
            collection_name="hr_policy",
            embedding_function=embeddings,
            persist_directory=chroma_path
        )

        existing_data = vector_db.get()

        if len(existing_data["ids"]) > 0:

            vector_db.delete(
                ids=existing_data["ids"]
            )

        vector_db.add_documents(
            chunks
        )

        with open(
            hash_path,
            "w"
        ) as file:

            file.write(current_hash)

        print(
            "Vector DB updated!"
        )

    else:

        print(
            "Documents have not changed."
        )

        print(
            "Loading existing Vector DB..."
        )

        vector_db = Chroma(
            collection_name="hr_policy",
            embedding_function=embeddings,
            persist_directory=chroma_path
        )

    return vector_db