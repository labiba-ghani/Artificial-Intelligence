"""Study mode selection for the SmartStudy Assistant."""

import streamlit as st

from services import document_storage_service


MODE_LABELS = {
    "general": "General AI Assistant",
    "active_book": "Study Active Book",
    "library": "Search My Bookshelf",
}


def render_study_mode():
    """Render study mode and document selection controls."""

    with st.container(key="ss_assistant_study_mode"):

        st.subheader("How would you like to study?")

        mode = st.radio(
            "Study mode",
            options=list(MODE_LABELS),
            format_func=lambda value: MODE_LABELS[value],
            horizontal=True,
            key="assistant_study_mode",
            label_visibility="collapsed",
        )

        if mode == "general":

            st.caption(
                "Explore academic topics using Scribble "
                "and its intelligent learning tools."
            )

            return mode, []

        if mode == "active_book":

            file_id = st.session_state.get("pdf_file_id")

            if (
                not file_id
                or not document_storage_service.document_exists(
                    file_id
                )
            ):

                st.info(
                    "Open a saved book from Study Documents "
                    "before using this mode."
                )

                st.page_link(
                    "ui/pages/documents.py",
                    label="Visit your bookshelf",
                    icon=":material/menu_book:",
                )

                return mode, []

            st.caption("Currently studying")

            st.text(
                st.session_state.get(
                    "pdf_filename",
                    "Active book",
                )
            )

            st.caption(
                "Answers will be grounded in this book."
            )

            return mode, [file_id]

        documents = document_storage_service.list_documents()

        if not documents:

            st.info(
                "Your bookshelf is empty. "
                "Upload a PDF to begin."
            )

            st.page_link(
                "ui/pages/documents.py",
                label="Visit your bookshelf",
                icon=":material/menu_book:",
            )

            return mode, []

        names = {
            document["file_id"]: (
                f"{document['filename']} "
                f"({document['page_count']} pages)"
            )
            for document in documents
        }

        selected = st.multiselect(
            "Choose books to study",
            options=list(names),
            format_func=lambda file_id: names[file_id],
            key="assistant_selected_books",
            placeholder="Select one or more saved books",
        )

        if selected:

            st.caption(
                f"{len(selected)} selected "
                f"{'book' if len(selected) == 1 else 'books'}. "
                "Answers will use the selected sources."
            )

        else:

            st.caption(
                "Select books before submitting a question."
            )

        return mode, selected
