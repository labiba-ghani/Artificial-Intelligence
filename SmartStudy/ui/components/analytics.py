"""Presentation components for the learning progress journal."""
from html import escape
import streamlit as st
from ui.components.artwork import artwork_html


def render_header() -> None:
    st.html(f"""<section class="ss-journal-hero">
      <div><div class="ss-journal-eyebrow">YOUR PROGRESS JOURNAL</div>
      <div class="ss-journal-note">Small steps. Big discoveries.</div>
      <h1>Look how far you've come.</h1>
      <p>Every question, discovery and little victory matters.</p></div>
      {artwork_html("illustrations", "journal", width=150)}
    </section>""")


def encouragement(accuracy: float) -> str:
    if accuracy >= 80:
        return "Your practice is paying off. Keep revisiting what you have learned."
    if accuracy >= 50:
        return "Keep building confidence by reviewing the questions you missed."
    return "Every attempt is a chance to learn. Try reviewing a topic before your next quiz."


def render_encouragement(accuracy: float) -> None:
    st.html(f'<aside class="ss-journal-encouragement"><strong>A little encouragement</strong><p>{escape(encouragement(accuracy))}</p></aside>')


def render_empty(message: str) -> None:
    st.html(f'<div class="ss-journal-empty">{artwork_html("mascot", "waiting", width=76)}<span>{escape(message)}</span></div>')
