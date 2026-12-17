"""Persistent bookshelf presentation components."""

import streamlit as st

from services import document_storage_service as storage


def format_file_size(size):
    """Format original PDF size for display."""

    if size < 1024:
        return f"{size} B"

    if size < 1024 * 1024:
        return f"{size / 1024:.1f} KB"

    return f"{size / (1024 * 1024):.1f} MB"


def render_bookshelf(
    on_open,
    on_delete,
    on_rename,
):
    """Display and manage the persistent document library."""

    with st.container(key="ss_bookshelf"):

        st.subheader("Your Bookshelf")

        st.caption(
            "Your books stay here until you choose to delete them."
        )

        try:
            statistics = storage.get_library_statistics()

            first, second, third = st.columns(3)

            first.metric(
                "Saved Books",
                statistics["total_documents"],
            )

            second.metric(
                "Total Pages",
                f'{statistics["total_pages"]:,}',
            )

            third.metric(
                "PDF Storage",
                format_file_size(
                    statistics["total_bytes"]
                ),
            )

            query = st.text_input(
                "Search your bookshelf",
                placeholder="Find a book...",
                key="bookshelf_search",
            )

            documents = storage.list_documents(query)

        except Exception:
            st.error("Unable to load your bookshelf.")
            return

        if not documents:
            if query.strip():
                st.info("No matching books found.")
            else:
                st.info(
                    "Your bookshelf is empty. "
                    "Upload a PDF to begin."
                )
            return

        for document in documents:

            file_id = document["file_id"]

            active = (
                st.session_state.get("pdf_file_id")
                == file_id
            )

            with st.container(
                border=True,
                key=f"bookshelf_{file_id}",
            ):

                st.text(document["filename"])

                st.caption(
                    f'{document["page_count"]:,} pages · '
                    f'{format_file_size(document["file_size"])} · '
                    f'Added {document["created_at"][:10]}'
                )

                if active:
                    st.caption("Currently studying")

                elif document["has_text"]:
                    st.caption("Ready to explore")

                else:
                    st.caption("Text retrieval unavailable")

                first, second = st.columns(2)

                with first:

                    if st.button(
                        "Currently Open" if active else "Open Book",
                        key=f"open_{file_id}",
                        icon=":material/menu_book:",
                        disabled=active,
                        width="stretch",
                    ):
                        on_open(file_id)

                with second:

                    if st.button(
                        "Prepare Download",
                        key=f"prepare_download_{file_id}",
                        icon=":material/download:",
                        width="stretch",
                    ):
                        st.session_state[
                            "bookshelf_download_id"
                        ] = file_id

                if (
                    st.session_state.get(
                        "bookshelf_download_id"
                    ) == file_id
                ):
                    try:
                        st.download_button(
                            "Download PDF",
                            data=storage.get_pdf_bytes(file_id),
                            file_name=document["filename"],
                            mime="application/pdf",
                            key=f"download_{file_id}",
                            width="stretch",
                        )

                    except Exception:
                        st.error("Unable to prepare this PDF.")

                with st.expander("Manage book"):

                    with st.form(
                        key=f"rename_form_{file_id}"
                    ):

                        new_name = st.text_input(
                            "Book name",
                            value=document["filename"],
                            max_chars=255,
                        )

                        if st.form_submit_button(
                            "Rename Book",
                            width="stretch",
                        ):
                            on_rename(file_id, new_name)

                    st.divider()

                    confirmed = st.checkbox(
                        "I understand this will delete the saved PDF.",
                        key=f"confirm_delete_{file_id}",
                    )

                    if st.button(
                        "Delete Book",
                        key=f"delete_{file_id}",
                        icon=":material/delete:",
                        disabled=not confirmed,
                        width="stretch",
                    ):
                        on_delete(file_id)