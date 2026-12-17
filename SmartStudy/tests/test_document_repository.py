"""Tests for the persistent document repository."""

import hashlib
import sqlite3

import pytest

from database import db_manager, document_repository
from database.migrations import migrate_database


@pytest.fixture(autouse=True)
def isolated_database(tmp_path, monkeypatch):
    database_path = tmp_path / "test_documents.db"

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
def sample_document():
    pdf_bytes = b"%PDF-1.7 sample repository content"

    text = "Artificial intelligence supports intelligent learning."

    return {
        "file_id": hashlib.sha256(pdf_bytes).hexdigest(),
        "filename": "Artificial Intelligence.pdf",
        "pdf_bytes": pdf_bytes,
        "pdf_data": {
            "page_count": 1,
            "pages": [
                {
                    "page_number": 1,
                    "text": text,
                }
            ],
            "full_text": text,
            "has_text": True,
        },
        "chunks": [
            {
                "chunk_id": 1,
                "page_number": 1,
                "text": text,
            }
        ],
    }


def test_save_document(sample_document):
    assert document_repository.save_document(
        **sample_document
    ) is True


def test_document_exists(sample_document):
    document_repository.save_document(**sample_document)

    assert document_repository.document_exists(
        sample_document["file_id"]
    )


def test_missing_document():
    assert document_repository.get_document("missing") is None

    assert not document_repository.document_exists("missing")


def test_retrieve_document(sample_document):
    document_repository.save_document(**sample_document)

    document = document_repository.get_document(
        sample_document["file_id"]
    )

    assert document["filename"] == sample_document["filename"]

    assert document["pdf_bytes"] == sample_document["pdf_bytes"]

    assert document["pdf_data"] == sample_document["pdf_data"]

    assert document["chunks"] == sample_document["chunks"]


def test_duplicate_prevention(sample_document):
    assert document_repository.save_document(
        **sample_document
    ) is True

    assert document_repository.save_document(
        **sample_document
    ) is False

    assert len(document_repository.list_documents()) == 1


def test_list_documents(sample_document):
    document_repository.save_document(**sample_document)

    documents = document_repository.list_documents()

    assert len(documents) == 1

    assert documents[0]["filename"] == sample_document["filename"]

    assert "pdf_bytes" not in documents[0]

    assert "pdf_data_json" not in documents[0]

    assert "chunks_json" not in documents[0]


def test_empty_library():
    assert document_repository.list_documents() == []


def test_rename_document(sample_document):
    document_repository.save_document(**sample_document)

    file_id = sample_document["file_id"]

    assert document_repository.rename_document(
        file_id,
        "Updated AI Book.pdf",
    )

    document = document_repository.get_document(file_id)

    assert document["filename"] == "Updated AI Book.pdf"


def test_rename_missing_document():
    assert not document_repository.rename_document(
        "missing",
        "Updated.pdf",
    )


def test_delete_document(sample_document):
    document_repository.save_document(**sample_document)

    file_id = sample_document["file_id"]

    assert document_repository.delete_document(file_id)

    assert document_repository.get_document(file_id) is None

    assert not document_repository.document_exists(file_id)

    assert document_repository.list_documents() == []


def test_delete_missing_document():
    assert not document_repository.delete_document("missing")


def test_library_statistics(sample_document):
    document_repository.save_document(**sample_document)

    statistics = document_repository.get_library_statistics()

    assert statistics["total_documents"] == 1

    assert statistics["total_bytes"] == len(
        sample_document["pdf_bytes"]
    )

    assert statistics["total_pages"] == 1

    assert statistics["total_chunks"] == 1


def test_empty_library_statistics():
    assert document_repository.get_library_statistics() == {
        "total_documents": 0,
        "total_bytes": 0,
        "total_pages": 0,
        "total_chunks": 0,
    }


def test_persistence_across_connections(sample_document):
    document_repository.save_document(**sample_document)

    db_manager.initialize_database()

    document = document_repository.get_document(
        sample_document["file_id"]
    )

    assert document is not None

    assert document["pdf_bytes"] == sample_document["pdf_bytes"]

    assert document["chunks"] == sample_document["chunks"]


def test_schema_version(isolated_database):
    with sqlite3.connect(isolated_database) as connection:
        version = connection.execute(
            "PRAGMA user_version"
        ).fetchone()[0]

        assert version == 3

        tables = {
            row[0]
            for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            )
        }

        assert "documents" in tables
        assert "learning_history" in tables
        assert "practice_sessions" in tables