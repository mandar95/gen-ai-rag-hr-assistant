import hashlib
from pathlib import Path

from langchain_core.documents import Document


def get_documents_hash(documents_path):

    hash_object = hashlib.md5()

    document_files = sorted(
        Path(documents_path).glob("*.txt")
    )

    for file_path in document_files:

        hash_object.update(
            file_path.name.encode("utf-8")
        )

        with open(file_path, "rb") as file:
            hash_object.update(file.read())

    return hash_object.hexdigest()


def load_documents(documents_path):

    documents = []

    document_files = sorted(
        Path(documents_path).glob("*.txt")
    )

    for file_path in document_files:

        print(
            f"Loading document: {file_path.name}"
        )

        with open(
            file_path,
            "r",
            encoding="utf-8"
        ) as file:

            text = file.read()

        document = Document(
            page_content=text,
            metadata={
                "source": file_path.name
            }
        )

        documents.append(document)

    return documents