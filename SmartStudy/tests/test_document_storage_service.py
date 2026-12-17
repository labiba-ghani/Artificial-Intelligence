"""Tests for SmartStudy's persistent document storage service."""

import sqlite3

import pymupdf
import pytest

from database import db_manager
from database.migrations import migrate_database
from services import document_storage_service as storage
from services import pdf_service


@pytest.fixture(autouse=True)
def isolated_database(tmp_path, monkeypatch):
    database_path = tmp_path / "test_storage.db"

    monkeypatch.setattr(
        db_manager,
        "initialize_database",
        lambda: migrate_database(database_path),
    )

    monkeypatch.setattr(
        db_manager,
        "get_database_connection",
        lambda: sqlite3.connect(database_path),
    )

    migrate_database(database_path)

    return database_path


@pytest.fixture
def sample_pdf():
    with pymupdf.open() as document:
        page = document.new_page()

        page.insert_text(
            (72, 72),
            "Artificial intelligence uses intelligent agents.\n"
            "Machine learning learns patterns from data.\n"
            "Constraint satisfaction problems use variables,\n"
            "domains and constraints.",
        )

        return document.tobytes()


@pytest.fixture
def blank_pdf():
    with pymupdf.open() as document:
        document.new_page()
        return document.tobytes()


def test_upload_document(sample_pdf):
    result = storage.upload_document(
        "AI Book.pdf",
        sample_pdf,
    )

    assert result["created"] is True
    assert len(result["file_id"]) == 64


def test_load_document(sample_pdf):
    result = storage.upload_document(
        "AI Book.pdf",
        sample_pdf,
    )

    document = storage.load_document(result["file_id"])

    assert document["filename"] == "AI Book.pdf"
    assert document["pdf_data"]["has_text"] is True
    assert document["pdf_data"]["page_count"] == 1
    assert len(document["chunks"]) > 0
    assert document["retriever"] is not None


def test_duplicate_upload(sample_pdf):
    first = storage.upload_document(
        "AI Book.pdf",
        sample_pdf,
    )

    second = storage.upload_document(
        "Another Filename.pdf",
        sample_pdf,
    )

    assert first["created"] is True
    assert second["created"] is False

    assert first["file_id"] == second["file_id"]

    assert len(storage.list_documents()) == 1


def test_duplicate_skips_extraction(sample_pdf, monkeypatch):
    storage.upload_document("AI Book.pdf", sample_pdf)

    def unexpected_extraction(*args, **kwargs):
        pytest.fail("Duplicate PDF was processed again.")

    monkeypatch.setattr(
        pdf_service,
        "extract_pdf_text",
        unexpected_extraction,
    )

    result = storage.upload_document(
        "Duplicate.pdf",
        sample_pdf,
    )

    assert result["created"] is False


def test_restore_without_pdf_extraction(sample_pdf, monkeypatch):
    result = storage.upload_document(
        "AI Book.pdf",
        sample_pdf,
    )

    def unexpected_extraction(*args, **kwargs):
        pytest.fail("Saved PDF was extracted again.")

    monkeypatch.setattr(
        pdf_service,
        "extract_pdf_text",
        unexpected_extraction,
    )

    document = storage.load_document(result["file_id"])

    assert document["retriever"] is not None


def test_restored_rag_retrieval(sample_pdf):
    result = storage.upload_document(
        "AI Book.pdf",
        sample_pdf,
    )

    document = storage.load_document(result["file_id"])

    sources = document["retriever"].search(
        "What is machine learning?",
        min_score=0.0,
    )

    assert sources

    assert sources[0]["page_number"] == 1

    assert "Machine learning" in sources[0]["text"]


def test_blank_pdf_storage(blank_pdf):
    result = storage.upload_document(
        "Blank Book.pdf",
        blank_pdf,
    )

    document = storage.load_document(result["file_id"])

    assert document["pdf_data"]["has_text"] is False

    assert document["chunks"] == []

    assert document["retriever"] is None


def test_search_library(sample_pdf):
    storage.upload_document(
        "Artificial Intelligence.pdf",
        sample_pdf,
    )

    assert len(storage.list_documents("artificial")) == 1

    assert len(storage.list_documents("INTELLIGENCE")) == 1

    assert storage.list_documents("database") == []


def test_rename_document(sample_pdf):
    result = storage.upload_document(
        "Old Name.pdf",
        sample_pdf,
    )

    file_id = result["file_id"]

    assert storage.rename_document(
        file_id,
        "New Name",
    )

    document = storage.load_document(file_id)

    assert document["filename"] == "New Name.pdf"


def test_delete_document(sample_pdf):
    result = storage.upload_document(
        "AI Book.pdf",
        sample_pdf,
    )

    file_id = result["file_id"]

    assert storage.delete_document(file_id)

    assert storage.list_documents() == []

    with pytest.raises(ValueError):
        storage.load_document(file_id)


def test_download_original_pdf(sample_pdf):
    result = storage.upload_document(
        "AI Book.pdf",
        sample_pdf,
    )

    downloaded = storage.get_pdf_bytes(result["file_id"])

    assert downloaded == sample_pdf


def test_library_statistics(sample_pdf):
    storage.upload_document("AI Book.pdf", sample_pdf)

    statistics = storage.get_library_statistics()

    assert statistics["total_documents"] == 1

    assert statistics["total_bytes"] == len(sample_pdf)

    assert statistics["total_pages"] == 1


@pytest.mark.parametrize(
    "filename",
    [
        "",
        " ",
        "../book.pdf",
        "folder/book.pdf",
        "book?.pdf",
        "book\x00.pdf",
        "a" * 256,
        None,
    ],
)
def test_invalid_filename(filename):
    with pytest.raises(ValueError):
        storage.validate_filename(filename)


def test_filename_normalization():
    assert storage.validate_filename(
        "  AI Book  "
    ) == "AI Book.pdf"


@pytest.mark.parametrize(
    "content",
    [
        b"",
        b"Not a PDF",
        b"Invalid file",
    ],
)
def test_invalid_pdf(content):
    with pytest.raises(ValueError):
        storage.upload_document("Invalid.pdf", content)

    assert storage.list_documents() == []


def test_invalid_pdf_type():
    with pytest.raises(TypeError):
        storage.validate_pdf_bytes("not bytes")


def test_oversized_pdf(monkeypatch):
    monkeypatch.setattr(storage, "MAX_FILE_SIZE", 10)

    with pytest.raises(ValueError, match="size limit"):
        storage.validate_pdf_bytes(
            b"%PDF-1.7 oversized content"
        )


def test_missing_document():
    with pytest.raises(ValueError):
        storage.load_document("missing")


def test_missing_pdf_download():
    with pytest.raises(ValueError):
        storage.get_pdf_bytes("missing")


def test_multiple_saved_documents(sample_pdf, blank_pdf):
    first = storage.upload_document(
        "AI Book.pdf",
        sample_pdf,
    )

    second = storage.upload_document(
        "Another Book.pdf",
        blank_pdf,
    )

    assert first["file_id"] != second["file_id"]

    assert len(storage.list_documents()) == 2

    storage.delete_document(first["file_id"])

    assert len(storage.list_documents()) == 1

    assert storage.load_document(
        second["file_id"]
    )["filename"] == "Another Book.pdf"