"""Business logic for SmartStudy's persistent document library."""

import hashlib
import re

from database import document_repository
from services import pdf_service, text_service, rag_service


MAX_FILE_SIZE = 100 * 1024 * 1024
MAX_FILENAME_LENGTH = 255


def validate_filename(filename):
    """Validate and normalize a document display name."""

    if not isinstance(filename, str):
        raise ValueError("Invalid document filename.")

    filename = filename.strip()

    if not filename:
        raise ValueError("Document filename cannot be empty.")

    if re.search(r'[<>:"/\\|?*\x00-\x1f]', filename):
        raise ValueError("Filename contains invalid characters.")

    if not filename.lower().endswith(".pdf"):
        filename += ".pdf"

    if len(filename) > MAX_FILENAME_LENGTH:
        raise ValueError("Document filename is too long.")

    return filename


def validate_pdf_bytes(pdf_bytes):
    """Validate uploaded PDF content before processing."""

    if not isinstance(pdf_bytes, bytes):
        raise TypeError("PDF content must contain bytes.")

    if not pdf_bytes:
        raise ValueError("The uploaded PDF is empty.")

    if len(pdf_bytes) > MAX_FILE_SIZE:
        raise ValueError("PDF exceeds the 100 MB size limit.")

    if not pdf_bytes.startswith(b"%PDF-"):
        raise ValueError("The uploaded file is not a valid PDF.")


def generate_document_id(pdf_bytes):
    """Generate a stable SHA-256 document fingerprint."""

    return hashlib.sha256(pdf_bytes).hexdigest()


def document_exists(file_id):
    """Check whether a book is saved in the library."""

    return document_repository.document_exists(file_id)


def upload_document(filename, pdf_bytes):
    """Process and persist a PDF, avoiding duplicate uploads."""

    filename = validate_filename(filename)
    validate_pdf_bytes(pdf_bytes)

    file_id = generate_document_id(pdf_bytes)

    if document_exists(file_id):
        return {
            "file_id": file_id,
            "created": False,
        }

    pdf_data = pdf_service.extract_pdf_text(pdf_bytes)

    chunks = []

    if pdf_data["has_text"]:
        chunks = text_service.create_text_chunks(
            pdf_data["pages"]
        )

    created = document_repository.save_document(
        file_id=file_id,
        filename=filename,
        pdf_bytes=pdf_bytes,
        pdf_data=pdf_data,
        chunks=chunks,
    )

    return {
        "file_id": file_id,
        "created": created,
    }


def load_document(file_id):
    """Restore a saved document and rebuild its RAG retriever."""

    document = document_repository.get_document(file_id)

    if document is None:
        raise ValueError("Document not found in the library.")

    retriever = None

    if document["has_text"] and document["chunks"]:
        try:
            retriever = rag_service.DocumentRetriever(
                document["chunks"]
            )
        except ValueError as exc:
            if "empty vocabulary" not in str(exc).lower():
                raise

    return {
        "file_id": document["file_id"],
        "filename": document["filename"],
        "pdf_data": document["pdf_data"],
        "chunks": document["chunks"],
        "retriever": retriever,
    }


def load_document_for_retrieval(file_id):
    """Load searchable chunks without rebuilding an individual index."""

    document = document_repository.get_document_chunks(file_id)

    if document is None:
        raise ValueError("Document not found in the library.")

    return document


def list_documents(query=""):
    """Retrieve and optionally search the saved library."""

    if not isinstance(query, str):
        raise ValueError("Invalid search query.")

    documents = document_repository.list_documents()

    query = query.strip().casefold()

    if not query:
        return documents

    return [
        document
        for document in documents
        if query in document["filename"].casefold()
    ]


def rename_document(file_id, filename):
    """Rename an existing document."""

    filename = validate_filename(filename)

    return document_repository.rename_document(
        file_id,
        filename,
    )


def delete_document(file_id):
    """Remove a document from persistent storage."""

    return document_repository.delete_document(file_id)


def get_library_statistics():
    """Retrieve library usage statistics."""

    return document_repository.get_library_statistics()


def get_pdf_bytes(file_id):
    """Retrieve the original PDF for downloading."""

    document = document_repository.get_document(file_id)

    if document is None:
        raise ValueError("Document not found in the library.")

    return document["pdf_bytes"]