"""Persistent learning history page for SmartStudy."""

import streamlit as st

from services import memory_service


def render() -> None:
    """Render recently saved learning interactions."""

    st.header("📚 Learning History")

    st.write(
        "View your recently saved questions, "
        "document answers, and quiz results."
    )

    if st.button("Refresh Learning History"):

        try:
            history = memory_service.retrieve_learning_history(
                limit=10
            )

            st.session_state["learning_history"] = history

        except Exception as error:
            st.error(
                "Unable to retrieve learning history."
            )

            st.caption(
                f"Error type: {type(error).__name__}"
            )

    if "learning_history" not in st.session_state:
        return

    history = st.session_state["learning_history"]

    if not history:
        st.info(
            "No learning activity has been saved yet."
        )
        return

    for record in history:

        with st.expander(
            f"{record['interaction_type']} — "
            f"{record['topic'][:60]}"
        ):

            st.write(
                f"**Date:** {record['created_at']}"
            )

            st.write(
                f"**Topic:** {record['topic']}"
            )

            st.write("**Content:**")

            st.text(record["content"])

            if record["score"] is not None:
                st.write(
                    f"**Score:** {record['score']} / 1"
                )

if __name__ == "__main__":
    render()
