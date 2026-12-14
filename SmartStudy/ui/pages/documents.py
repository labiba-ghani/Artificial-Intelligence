
"""Study document upload and retrieval interface."""

import hashlib

import streamlit as st

from services import (
    pdf_service,
    text_service,
    rag_service,
    rag_answer_service,
    memory_service,
)

from ui.components.documents import (
    render_documents_header,
    render_section_heading,
    render_document_empty_state,
    render_document_identity,
    render_document_statistics,
    render_document_answer_header,
    render_document_thinking,
    render_source_heading,
)

from ui.session import (
    clear_document_state,
    get_provider,
    has_active_document,
    has_searchable_document,
    is_same_document,
    store_document,
)

from ui.quiz_persistence import prepare_quiz_reset

from ui.theme import load_stylesheet


def remove_document() -> None:
    """Remove the active document and dependent learning state."""

    if not prepare_quiz_reset(st.session_state):
        st.warning(
            "Unable to remove the document. "
            "Save any pending quiz answer first "
            "or try again."
        )
        return

    clear_document_state(st.session_state)

    st.session_state.pop("document_question", None)

    st.session_state["document_upload_generation"] = (
        st.session_state.get("document_upload_generation", 0) + 1
    )


def process_document(uploaded_file) -> None:
    """Process an uploaded PDF using existing services."""

    pdf_bytes = uploaded_file.getvalue()

    file_id = hashlib.sha256(pdf_bytes).hexdigest()

    if is_same_document(st.session_state, file_id):
        return

    with st.spinner("Preparing your lecture notes..."):

        pdf_data = pdf_service.extract_pdf_text(pdf_bytes)

        if pdf_data["has_text"]:

            chunks = text_service.create_text_chunks(
                pdf_data["pages"]
            )

            retriever = rag_service.DocumentRetriever(chunks)

        else:
            chunks = []
            retriever = None

        if not prepare_quiz_reset(st.session_state):
            st.warning(
                "Unable to replace the document. "
                "Save any pending quiz answer first "
                "or try again."
            )
            return

        store_document(
            st.session_state,
            file_id=file_id,
            filename=uploaded_file.name,
            pdf_data=pdf_data,
            chunks=chunks,
            retriever=retriever,
        )


def render_document_information() -> None:
    """Display the active document and extracted content."""

    pdf_data = st.session_state["pdf_data"]
    chunks = st.session_state["pdf_chunks"]

    with st.container(key="ss_active_document"):

        render_document_identity(
            filename=st.session_state.get(
                "pdf_filename",
                "Lecture notes",
            ),
            searchable=has_searchable_document(
                st.session_state
            ),
        )

        render_document_statistics(
            page_count=pdf_data["page_count"],
            chunk_count=len(chunks),
            character_count=len(pdf_data["full_text"]),
        )

        if not pdf_data["has_text"]:

            st.warning(
                "No readable text was found in this PDF. "
                "It may contain scanned images instead "
                "of selectable text."
            )

        else:

            with st.expander("Preview text chunks"):

                for chunk in chunks[:5]:

                    st.write(
                        f"Chunk {chunk['chunk_id']} "
                        f"— Page {chunk['page_number']}"
                    )

                    st.text(chunk["text"])
                    st.divider()

            with st.expander("View extracted text"):

                st.text_area(
                    "Document content",
                    value=pdf_data["full_text"],
                    height=300,
                    disabled=True,
                    key=(
                        "document_preview_"
                        + st.session_state["pdf_file_id"]
                    ),
                )

        left, right = st.columns(2)

        with left:

            if has_searchable_document(st.session_state):

                st.page_link(
                    "ui/pages/quizzes.py",
                    label="Practice with a quiz",
                    icon=":material/quiz:",
                )

        with right:

            st.button(
                "Remove Active Document",
                on_click=remove_document,
                icon=":material/delete:",
                width="stretch",
            )


def render_document_answer() -> None:
    """Display the stored answer and retrieved sources."""

    result = st.session_state.get("document_result")

    if result is None:
        return

    with st.container(key="ss_document_answer"):

        render_document_answer_header()

        st.markdown(
            result["answer"],
            unsafe_allow_html=False,
        )

        if not result["sources"]:

            st.info(
                "No matching source passages were returned "
                "for this question."
            )

            return

        chunks = st.session_state["pdf_chunks"]

        with st.expander("📚 View Retrieved Sources"):

            for source in result["sources"]:

                render_source_heading(
                    page_number=source["page_number"],
                    chunk_id=source["chunk_id"],
                    score=source["score"],
                )

                matching_chunk = next(
                    (
                        chunk
                        for chunk in chunks
                        if chunk["chunk_id"]
                        == source["chunk_id"]
                    ),
                    None,
                )

                if matching_chunk:
                    st.text(matching_chunk["text"])

                st.divider()


def render_document_questions() -> None:
    """Handle document-based questions."""

    render_section_heading(
        "Study with Scribble",
        "Discover answers directly from your lecture notes.",
    )

    with st.container(key="ss_document_composer"):

        st.caption(
            f"Active AI provider: "
            f"{get_provider(st.session_state).capitalize()}"
        )

        question = st.text_area(
            "Enter your question about the uploaded notes:",
            placeholder=(
                "Example: Explain primary keys "
                "according to these notes."
            ),
            key="document_question",
            height=110,
        )

        left, right = st.columns([3, 2])

        with left:

            st.html(
                """
                <div class="ss-documents-note">
                    Curiosity is the beginning of understanding.
                </div>
                """
            )

        with right:

            submitted = st.button(
                "Ask About Document",
                type="primary",
                width="stretch",
                icon=":material/arrow_forward:",
            )

    if submitted:

        if not question.strip():

            st.warning("Please enter a question.")

        else:

            st.session_state.pop("document_result", None)

            loading = st.empty()

            try:

                with loading.container():

                    render_document_thinking()

                    result = (
                        rag_answer_service.answer_from_document(
                            question=question.strip(),
                            retriever=st.session_state[
                                "pdf_retriever"
                            ],
                            provider=get_provider(
                                st.session_state
                            ),
                        )
                    )

                st.session_state["document_result"] = result

            except Exception:

                st.error(
                    "Unable to generate the document answer."
                )

            else:

                try:

                    memory_service.record_learning_activity(
                        interaction_type="document_question",
                        topic=question.strip(),
                        content=result["answer"],
                    )

                except Exception:

                    st.warning(
                        "The document answer was generated, "
                        "but could not be saved to learning history."
                    )

            finally:

                loading.empty()

    render_document_answer()


def render() -> None:
    """Render the redesigned study documents page."""

    load_stylesheet("documents.css")

    with st.container(key="ss_documents_page"):

        render_documents_header()

        render_section_heading(
            "Add to your bookshelf",
            "Keep your learning material close at hand.",
        )

        with st.container(key="ss_document_upload"):

            generation = st.session_state.get(
                "document_upload_generation",
                0,
            )

            uploaded_file = st.file_uploader(
                "Choose a PDF file",
                type=["pdf"],
                help=(
                    "Upload a text-based PDF "
                    "containing lecture notes."
                ),
                key=f"document_uploader_{generation}",
            )

            st.caption(
                "PDF documents only · Maximum file size: 100 MB"
            )

        if uploaded_file is not None:

            try:

                process_document(uploaded_file)

            except Exception:

                st.error(
                    "Unable to process this PDF. "
                    "Please select a valid, readable PDF file."
                )

                if has_active_document(st.session_state):

                    st.info(
                        "Your previously processed document "
                        "remains available."
                    )

        if not has_active_document(st.session_state):

            render_document_empty_state()

            return

        render_document_information()

        if has_searchable_document(st.session_state):

            render_document_questions()


if __name__ == "__main__":
    render()
