"""Personalized learning recommendations page."""

import streamlit as st

from services import recommendation_service


def render() -> None:
    """Render personalized revision recommendations."""

    st.header("🎯 Personalized Learning Recommendations")

    st.write(
        "SmartStudy analyses your previous quiz performance "
        "and recommends which topics you should revise."
    )

    try:
        recommendations = (
            recommendation_service.get_display_recommendations()
        )

        if not recommendations:
            st.info(
                "No personalized recommendations are available yet. "
                "Complete some quizzes to receive revision suggestions."
            )
            return

        for recommendation in recommendations:

            topic = recommendation["topic"]
            accuracy = recommendation["accuracy"]
            priority = recommendation["priority"]
            message = recommendation["recommendation"]

            with st.container(border=True):

                st.subheader(topic.title())

                col1, col2 = st.columns(2)

                with col1:
                    st.metric(
                        label="Quiz Accuracy",
                        value=f"{accuracy:.2f}%",
                    )

                with col2:
                    st.metric(
                        label="Revision Priority",
                        value=priority,
                    )

                st.progress(
                    min(max(accuracy / 100, 0.0), 1.0)
                )

                if priority == "High":
                    st.error(message)

                elif priority == "Medium":
                    st.warning(message)

                else:
                    st.success(message)

    except Exception as error:
        st.error(
            "Unable to load personalized recommendations."
        )

        st.caption(
            f"Error type: {type(error).__name__}"
        )

if __name__ == "__main__":
    render()
