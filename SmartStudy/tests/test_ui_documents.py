
"""Regression tests for the study documents interface."""

import hashlib

from unittest.mock import Mock, patch

import pytest

from ui.components import documents
from ui.pages import documents as page

import sqlite3

from database import db_manager
from database.migrations import migrate_database


@pytest.fixture
def state():

    return {}


@pytest.fixture
def mock_streamlit(state):

    with patch.object(page, "st") as mocked:

        mocked.session_state = state

        yield mocked


@pytest.fixture
def uploaded_file():

    uploaded = Mock()

    uploaded.name = "lecture-notes.pdf"
    uploaded.getvalue.return_value = b"%PDF-test-document"

    return uploaded


@pytest.fixture
def pdf_data():

    return {
        "page_count": 1,
        "pages": [
            {
                "page_number": 1,
                "text": "A primary key identifies a row.",
            }
        ],
        "full_text": "A primary key identifies a row.",
        "has_text": True,
    }


@pytest.fixture
def chunks():

    return [
        {
            "chunk_id": 1,
            "page_number": 1,
            "text": "A primary key identifies a row.",
        }
    ]


def test_process_document(
    mock_streamlit,
    state,
    uploaded_file,
    pdf_data,
    chunks,
):

    retriever = Mock()

    with (
        patch.object(
            page.pdf_service,
            "extract_pdf_text",
            return_value=pdf_data,
        ) as extract,
        patch.object(
            page.text_service,
            "create_text_chunks",
            return_value=chunks,
        ),
        patch.object(
            page.rag_service,
            "DocumentRetriever",
            return_value=retriever,
        ),
    ):

        page.process_document(uploaded_file)

        extract.assert_called_once_with(
            uploaded_file.getvalue()
        )

    assert state["pdf_filename"] == "lecture-notes.pdf"
    assert state["pdf_data"] == pdf_data
    assert state["pdf_chunks"] == chunks
    assert state["pdf_retriever"] is retriever


def test_duplicate_document_is_not_reprocessed(
    mock_streamlit,
    state,
    uploaded_file,
    pdf_data,
):
    """Verify that an active saved document is not reprocessed."""

    pdf_bytes = uploaded_file.getvalue()

    file_id = hashlib.sha256(pdf_bytes).hexdigest()

    # Save the document in the isolated test database.
    with patch.object(
        page.pdf_service,
        "extract_pdf_text",
        return_value=pdf_data,
    ):
        result = page.document_storage_service.upload_document(
            filename=uploaded_file.name,
            pdf_bytes=pdf_bytes,
        )

    assert result["created"] is True

    assert page.document_storage_service.document_exists(
        file_id
    )

    # Simulate the document already being active.
    state.update({
        "pdf_file_id": file_id,
        "pdf_data": pdf_data,
    })

    previous_state = state.copy()

    # Uploading the same active document must not
    # trigger extraction or retriever reconstruction.
    with (
        patch.object(
            page.pdf_service,
            "extract_pdf_text",
        ) as extract,
        patch.object(
            page.rag_service,
            "DocumentRetriever",
        ) as retriever,
    ):
        page.process_document(uploaded_file)

        extract.assert_not_called()
        retriever.assert_not_called()

    assert state == previous_state

    assert (
        page.document_storage_service
        .get_library_statistics()["total_documents"]
        == 1
    )


def test_scanned_document_does_not_create_retriever(
    mock_streamlit,
    state,
    uploaded_file,
):

    scanned_data = {
        "page_count": 1,
        "pages": [],
        "full_text": "",
        "has_text": False,
    }

    with (
        patch.object(
            page.pdf_service,
            "extract_pdf_text",
            return_value=scanned_data,
        ),
        patch.object(
            page.rag_service,
            "DocumentRetriever",
        ) as retriever,
    ):

        page.process_document(uploaded_file)

        retriever.assert_not_called()

    assert state["pdf_chunks"] == []
    assert state["pdf_retriever"] is None


def test_invalid_replacement_preserves_document(
    mock_streamlit,
    state,
    uploaded_file,
    pdf_data,
):

    state.update({
        "pdf_file_id": "previous-document",
        "pdf_data": pdf_data,
        "pdf_filename": "previous.pdf",
        "current_quiz": {"question": "Existing quiz"},
    })

    previous_state = state.copy()

    with patch.object(
        page.pdf_service,
        "extract_pdf_text",
        side_effect=ValueError("Invalid PDF"),
    ):

        with pytest.raises(ValueError):

            page.process_document(uploaded_file)

    assert state == previous_state


def test_remove_document_clears_dependent_state(
    mock_streamlit,
    state,
):

    state.update({
        "pdf_file_id": "document",
        "pdf_data": {},
        "pdf_chunks": [],
        "pdf_retriever": Mock(),
        "pdf_filename": "notes.pdf",
        "document_result": {"answer": "Previous answer"},
        "document_question": "Previous question",
        "current_quiz": {"question": "Quiz"},
        "quiz_result": {"score": 1},
        "provider": "ollama",
    })

    page.remove_document()

    assert "pdf_file_id" not in state
    assert "document_result" not in state
    assert "document_question" not in state
    assert "current_quiz" not in state
    assert "quiz_result" not in state
    assert state["provider"] == "ollama"
    assert state["document_upload_generation"] == 1


def test_uploader_generation_increases(
    mock_streamlit,
    state,
):

    page.remove_document()
    page.remove_document()

    assert state["document_upload_generation"] == 2


def test_document_identity_escapes_filename():

    with (
        patch.object(documents.st, "html") as html,
        patch.object(
            documents,
            "artwork_html",
            return_value="",
        ),
    ):

        documents.render_document_identity(
            "<script>alert(1)</script>.pdf",
            searchable=True,
        )

        rendered = html.call_args.args[0]

    assert "<script>" not in rendered
    assert "&lt;script&gt;" in rendered
    assert "Ready to explore" in rendered


def test_document_identity_displays_limited_status():

    with (
        patch.object(documents.st, "html") as html,
        patch.object(
            documents,
            "artwork_html",
            return_value="",
        ),
    ):

        documents.render_document_identity(
            "scanned.pdf",
            searchable=False,
        )

        rendered = html.call_args.args[0]

    assert "Text retrieval unavailable" in rendered


def test_document_statistics_display_actual_values():

    with patch.object(documents.st, "html") as html:

        documents.render_document_statistics(
            page_count=24,
            chunk_count=48,
            character_count=18420,
        )

        rendered = html.call_args.args[0]

    assert "Total Pages" in rendered
    assert "Text Chunks" in rendered
    assert "Characters" in rendered
    assert "18,420" in rendered


def test_source_metadata_is_displayed():

    with patch.object(documents.st, "html") as html:

        documents.render_source_heading(
            page_number=2,
            chunk_id=4,
            score=0.87654,
        )

        rendered = html.call_args.args[0]

    assert "Page 2" in rendered
    assert "Chunk 4" in rendered
    assert "0.8765" in rendered


@pytest.mark.parametrize("provider", ["groq", "ollama"])
def test_document_question_uses_selected_provider(
    mock_streamlit,
    state,
    provider,
):

    retriever = Mock()

    state.update({
        "provider": provider,
        "pdf_retriever": retriever,
        "pdf_chunks": [],
    })

    mock_streamlit.text_area.return_value = "  Explain BFS.  "
    mock_streamlit.columns.return_value = (MockContext(), MockContext())
    mock_streamlit.button.return_value = True

    result = {
        "answer": "BFS explores nodes level by level.",
        "sources": [],
    }

    with (
        patch.object(page, "render_section_heading"),
        patch.object(page, "render_document_thinking"),
        patch.object(page, "render_document_answer"),
        patch.object(
            page.rag_answer_service,
            "answer_from_document",
            return_value=result,
        ) as answer,
        patch.object(
            page.memory_service,
            "record_learning_activity",
        ) as memory,
    ):

        page.render_document_questions()

        answer.assert_called_once_with(
            question="Explain BFS.",
            retriever=retriever,
            provider=provider,
        )

        memory.assert_called_once_with(
            interaction_type="document_question",
            topic="Explain BFS.",
            content=result["answer"],
        )

    assert state["document_result"] == result


class MockContext:

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


def test_empty_question_does_not_call_provider(
    mock_streamlit,
):

    mock_streamlit.text_area.return_value = "   "
    mock_streamlit.columns.return_value = (MockContext(), MockContext())
    mock_streamlit.button.return_value = True

    with (
        patch.object(page, "render_section_heading"),
        patch.object(page, "render_document_answer"),
        patch.object(
            page.rag_answer_service,
            "answer_from_document",
        ) as answer,
        patch.object(
            page.memory_service,
            "record_learning_activity",
        ) as memory,
    ):

        page.render_document_questions()

        answer.assert_not_called()
        memory.assert_not_called()

    mock_streamlit.warning.assert_called_once_with(
        "Please enter a question."
    )


def test_provider_failure_clears_stale_answer(
    mock_streamlit,
    state,
):

    state.update({
        "pdf_retriever": Mock(),
        "document_result": {"answer": "Old answer"},
    })

    mock_streamlit.text_area.return_value = "Explain BFS."
    mock_streamlit.columns.return_value = (MockContext(), MockContext())
    mock_streamlit.button.return_value = True

    with (
        patch.object(page, "render_section_heading"),
        patch.object(page, "render_document_thinking"),
        patch.object(page, "render_document_answer"),
        patch.object(
            page.rag_answer_service,
            "answer_from_document",
            side_effect=RuntimeError("Sensitive details"),
        ),
        patch.object(
            page.memory_service,
            "record_learning_activity",
        ) as memory,
    ):

        page.render_document_questions()

        memory.assert_not_called()

    assert "document_result" not in state

    mock_streamlit.error.assert_called_once_with(
        "Unable to generate the document answer."
    )


def test_history_failure_preserves_answer(
    mock_streamlit,
    state,
):

    state["pdf_retriever"] = Mock()

    mock_streamlit.text_area.return_value = "Explain BFS."
    mock_streamlit.columns.return_value = (MockContext(), MockContext())
    mock_streamlit.button.return_value = True

    result = {
        "answer": "A valid document answer.",
        "sources": [],
    }

    with (
        patch.object(page, "render_section_heading"),
        patch.object(page, "render_document_thinking"),
        patch.object(page, "render_document_answer"),
        patch.object(
            page.rag_answer_service,
            "answer_from_document",
            return_value=result,
        ),
        patch.object(
            page.memory_service,
            "record_learning_activity",
            side_effect=RuntimeError("Database unavailable"),
        ),
    ):

        page.render_document_questions()

    assert state["document_result"] == result

    mock_streamlit.warning.assert_called_once()


def test_rerun_does_not_duplicate_history(
    mock_streamlit,
    state,
):

    state["document_result"] = {
        "answer": "Previously generated answer.",
        "sources": [],
    }

    mock_streamlit.text_area.return_value = "Explain BFS."
    mock_streamlit.columns.return_value = (MockContext(), MockContext())
    mock_streamlit.button.return_value = False

    with (
        patch.object(page, "render_section_heading"),
        patch.object(page, "render_document_answer") as render_answer,
        patch.object(
            page.rag_answer_service,
            "answer_from_document",
        ) as answer,
        patch.object(
            page.memory_service,
            "record_learning_activity",
        ) as memory,
    ):

        page.render_document_questions()

        answer.assert_not_called()
        memory.assert_not_called()
        render_answer.assert_called_once()

@pytest.fixture(autouse=True)
def isolated_document_database(tmp_path, monkeypatch):
    """Isolate document UI tests from the real library."""

    database_path = tmp_path / "test_ui_documents.db"

    migrate_database(database_path)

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

    return database_path