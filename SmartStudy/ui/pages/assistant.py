"""General AI assistant page for SmartStudy."""

import streamlit as st

from agent import smartstudy_agent
from services import memory_service
from ui.session import (
    clear_assistant_state,
    get_provider,
)


def render() -> None:
    """Render the general AI assistant interface."""

    st.header("🤖 SmartStudy AI Assistant")

    question = st.text_area(
        "What would you like to learn?",
        placeholder="Example: Which topic should I revise first?",
        key="assistant_question",
    )

    if st.button("Ask SmartStudy", type="primary"):

        if not question.strip():
            st.warning("Please enter a question first.")

        else:
            clear_assistant_state(st.session_state)

            with st.spinner("SmartStudy is thinking..."):

                try:
                    response = smartstudy_agent.run_agent_with_status(
                        question=question.strip(),
                        provider=get_provider(st.session_state),
                    )

                    st.session_state["general_response"] = response

                except Exception as error:
                    st.error(
                        "Something went wrong while processing "
                        "your question."
                    )

                    st.caption(
                        f"Technical details: {type(error).__name__}"
                    )

                else:
                    if response.can_save_history:

                        try:
                            memory_service.record_learning_activity(
                                interaction_type="general_question",
                                topic=question.strip(),
                                content=response.answer,
                            )

                        except Exception:
                            st.warning(
                                "Your answer was generated, but "
                                "could not be saved to learning history."
                            )

    if "general_response" in st.session_state:

        response = st.session_state["general_response"]

        st.subheader("SmartStudy's Answer")

        st.caption(
            f"AI Provider: {response.provider.capitalize()}"
        )

        if response.status == "failed":
            st.error(response.answer)

        else:
            if response.status == "partial":
                st.warning(
                    "The workflow was partially completed. "
                    "Available learning results are shown below."
                )

            st.markdown(response.answer)

if __name__ == "__main__":
    render()
