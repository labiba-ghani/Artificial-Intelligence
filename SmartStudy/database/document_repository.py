"""Persistent database operations for the document library."""

import json
import sqlite3
from contextlib import closing

from database import db_manager


def save_document(
    file_id,
    filename,
    pdf_bytes,
    pdf_data,
    chunks,
):
    """Save a processed PDF without creating duplicates."""

    db_manager.initialize_database()

    with closing(db_manager.get_database_connection()) as connection:
        with connection:
            cursor = connection.execute("""
                INSERT INTO documents (
                    file_id,
                    filename,
                    pdf_bytes,
                    file_size,
                    page_count,
                    chunk_count,
                    has_text,
                    pdf_data_json,
                    chunks_json
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(file_id) DO NOTHING
            """, (
                file_id,
                filename,
                pdf_bytes,
                len(pdf_bytes),
                pdf_data["page_count"],
                len(chunks),
                int(pdf_data["has_text"]),
                json.dumps(pdf_data, ensure_ascii=False),
                json.dumps(chunks, ensure_ascii=False),
            ))

            return cursor.rowcount == 1


def get_document(file_id):
    """Retrieve a saved document and its processed content."""

    db_manager.initialize_database()

    with closing(db_manager.get_database_connection()) as connection:
        connection.row_factory = sqlite3.Row

        record = connection.execute("""
            SELECT *
            FROM documents
            WHERE file_id = ?
        """, (file_id,)).fetchone()

        if record is None:
            return None

        document = dict(record)

        document["pdf_data"] = json.loads(
            document.pop("pdf_data_json")
        )

        document["chunks"] = json.loads(
            document.pop("chunks_json")
        )

        document["has_text"] = bool(document["has_text"])

        return document


def get_document_chunks(file_id):
    """Retrieve only the content required for document search."""

    db_manager.initialize_database()

    with closing(db_manager.get_database_connection()) as connection:
        connection.row_factory = sqlite3.Row

        record = connection.execute("""
            SELECT
                file_id,
                filename,
                has_text,
                chunks_json
            FROM documents
            WHERE file_id = ?
        """, (file_id,)).fetchone()

        if record is None:
            return None

        return {
            "file_id": record["file_id"],
            "filename": record["filename"],
            "has_text": bool(record["has_text"]),
            "chunks": json.loads(record["chunks_json"]),
        }


def get_document_chunks(file_id):
    """Retrieve only the content required for document search."""

    db_manager.initialize_database()

    with closing(db_manager.get_database_connection()) as connection:
        connection.row_factory = sqlite3.Row

        record = connection.execute("""
            SELECT
                file_id,
                filename,
                has_text,
                chunks_json
            FROM documents
            WHERE file_id = ?
        """, (file_id,)).fetchone()

        if record is None:
            return None

        return {
            "file_id": record["file_id"],
            "filename": record["filename"],
            "has_text": bool(record["has_text"]),
            "chunks": json.loads(record["chunks_json"]),
        }


def document_exists(file_id):
    """Check whether a document fingerprint already exists."""

    db_manager.initialize_database()

    with closing(db_manager.get_database_connection()) as connection:
        record = connection.execute("""
            SELECT 1
            FROM documents
            WHERE file_id = ?
        """, (file_id,)).fetchone()

        return record is not None


def list_documents():
    """Retrieve document metadata without loading PDF bytes."""

    db_manager.initialize_database()

    with closing(db_manager.get_database_connection()) as connection:
        connection.row_factory = sqlite3.Row

        records = connection.execute("""
            SELECT
                file_id,
                filename,
                file_size,
                page_count,
                chunk_count,
                has_text,
                created_at
            FROM documents
            ORDER BY created_at DESC, file_id ASC
        """).fetchall()

        return [dict(record) for record in records]


def rename_document(file_id, filename):
    """Update the display name of a saved document."""

    db_manager.initialize_database()

    with closing(db_manager.get_database_connection()) as connection:
        with connection:
            cursor = connection.execute("""
                UPDATE documents
                SET filename = ?
                WHERE file_id = ?
            """, (filename, file_id))

            return cursor.rowcount == 1


def delete_document(file_id):
    """Delete a document and its stored content."""

    db_manager.initialize_database()

    with closing(db_manager.get_database_connection()) as connection:
        connection.execute("PRAGMA secure_delete = ON")

        with connection:
            cursor = connection.execute("""
                DELETE FROM documents
                WHERE file_id = ?
            """, (file_id,))

            return cursor.rowcount == 1


def get_library_statistics():
    """Return document count and original PDF storage usage."""

    db_manager.initialize_database()

    with closing(db_manager.get_database_connection()) as connection:
        connection.row_factory = sqlite3.Row

        record = connection.execute("""
            SELECT
                COUNT(*) AS total_documents,
                COALESCE(SUM(file_size), 0) AS total_bytes,
                COALESCE(SUM(page_count), 0) AS total_pages,
                COALESCE(SUM(chunk_count), 0) AS total_chunks
            FROM documents
        """).fetchone()

        return dict(record)