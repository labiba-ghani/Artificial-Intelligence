
"""Reusable study document presentation components."""

from html import escape

import streamlit as st

from ui.components.artwork import artwork_html


def render_documents_header() -> None:
    """Render the personal bookshelf welcome banner."""

    st.html(
        f"""
        <div class="ss-documents-hero">
            <div class="ss-documents-hero-copy">
                <div class="ss-documents-eyebrow">
                    YOUR PERSONAL BOOKSHELF
                </div>

                <div class="ss-documents-note">
                    Every page holds a possibility.
                </div>

                <h1>A little library of your own.</h1>

                <p>
                    Bring your lecture notes to life.
                    Explore your documents, discover new ideas
                    and study with Scribble.
                </p>
            </div>

            <div class="ss-documents-hero-art">
                {artwork_html("illustrations", "books", width=170)}
            </div>
        </div>
        """
    )


def render_section_heading(
    title: str,
    description: str,
) -> None:
    """Render a consistent academic section heading."""

    st.html(
        f"""
        <div class="ss-documents-section">
            <h2>{escape(title)}</h2>
            <p>{escape(description)}</p>
        </div>
        """
    )


def render_document_empty_state() -> None:
    """Display an illustrated empty bookshelf."""

    st.html(
        f"""
        <div class="ss-documents-empty">
            {artwork_html("mascot", "waiting", width=110)}

            <h3>Your bookshelf is waiting.</h3>

            <p>
                Upload your first PDF to begin exploring
                your lecture notes with Scribble.
            </p>

            <div class="ss-documents-note">
                A new chapter begins with a single page.
            </div>
        </div>
        """
    )


def render_document_identity(
    filename: str,
    searchable: bool,
) -> None:
    """Display the active document and its retrieval status."""

    status = (
        "Ready to explore"
        if searchable
        else "Text retrieval unavailable"
    )

    status_class = "ready" if searchable else "limited"

    st.html(
        f"""
        <div class="ss-document-identity">
            {artwork_html("illustrations", "journal", width=76)}

            <div class="ss-document-identity-copy">
                <div class="ss-documents-eyebrow">
                    CURRENTLY STUDYING
                </div>

                <h3>{escape(filename)}</h3>

                <span class="ss-document-status {status_class}">
                    {status}
                </span>
            </div>
        </div>
        """
    )


def render_document_statistics(
    page_count: int,
    chunk_count: int,
    character_count: int,
) -> None:
    """Display compact document statistics."""

    statistics = (
        ("Total Pages", page_count, "blue"),
        ("Text Chunks", chunk_count, "green"),
        ("Characters", character_count, "blush"),
    )

    cards = []

    for label, value, accent in statistics:

        cards.append(
            f"""
            <div class="ss-document-stat ss-document-stat-{accent}">
                <div class="ss-document-stat-label">
                    {escape(label)}
                </div>

                <div class="ss-document-stat-value">
                    {value:,}
                </div>
            </div>
            """
        )

    st.html(
        '<div class="ss-document-stat-grid">'
        + "".join(cards)
        + "</div>"
    )


def render_document_answer_header() -> None:
    """Render Scribble's document answer identity."""

    st.html(
        f"""
        <div class="ss-document-answer-heading">
            {artwork_html("mascot", "studying", width=64)}

            <div>
                <h3>Scribble</h3>
                <p>Insights from your lecture notes</p>
            </div>
        </div>
        """
    )


def render_document_thinking() -> None:
    """Display friendly document retrieval feedback."""

    st.html(
        f"""
        <div class="ss-document-thinking">
            {artwork_html("mascot", "thinking", width=72)}

            <div>
                <strong>Scribble is exploring your notes...</strong>
                <p>Looking for relevant passages in your document.</p>
            </div>
        </div>
        """
    )


def render_source_heading(
    page_number: int,
    chunk_id: int,
    score: float,
) -> None:
    """Display retrieved source metadata safely."""

    st.html(
        f"""
        <div class="ss-document-source">
            <div>
                <strong>Page {escape(str(page_number))}</strong>
                <span> · Chunk {escape(str(chunk_id))}</span>
            </div>

            <span class="ss-source-score">
                Similarity: {score:.4f}
            </span>
        </div>
        """
    )
