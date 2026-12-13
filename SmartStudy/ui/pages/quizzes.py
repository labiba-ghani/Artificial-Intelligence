"""Adaptive quiz generation and evaluation interface."""

import streamlit as st

from services import (
    adaptive_quiz_service,
    quiz_service,
    memory_service,
)

from ui.session import (
    clear_quiz_state,
    get_provider,
    has_active_quiz,
    has_searchable_document,
    is_quiz_answer_locked,
)


def reset_quiz() -> None:
    """Reset quiz progress without removing the document."""

    clear_quiz_state(st.session_state)

    st.session_state.pop("quiz_answer_widget", None)


def remember_selected_answer() -> None:
    """Preserve an answer selection across page navigation."""

    if not is_quiz_answer_locked(st.session_state):

        st.session_state["quiz_selected_answer"] = (
            st.session_state.get("quiz_answer_widget")
        )


def generate_quiz(topic: str) -> None:
    """Generate a new adaptive quiz from the active document."""

    topic = topic.strip()

    if not topic:

        st.warning("Please enter a quiz topic.")
        return

    with st.spinner("Preparing your personalized quiz..."):

        try:

            difficulty = (
                adaptive_quiz_service.get_topic_quiz_difficulty(
                    topic=topic
                )
            )

            quiz = (
                adaptive_quiz_service.generate_adaptive_quiz_from_pdf(
                    chunks=st.session_state["pdf_chunks"],
                    topic=topic,
                    provider=get_provider(st.session_state),
                )
            )

        except ValueError:

            st.warning(
                "Unable to generate a valid quiz for this topic. "
                "Try a topic covered by your lecture notes."
            )

        except Exception:

            st.error(
                "Unable to generate the quiz. "
                "Please try again."
            )

        else:

            reset_quiz()

            st.session_state["current_quiz"] = quiz

            st.session_state["active_quiz_topic"] = topic

            st.session_state["quiz_difficulty"] = difficulty


def submit_answer(selected_answer) -> None:
    """Evaluate and save a quiz answer exactly once."""

    if is_quiz_answer_locked(st.session_state):
        return

    if selected_answer is None:

        st.warning("Please select an answer first.")
        return

    quiz = st.session_state["current_quiz"]

    try:

        result = quiz_service.evaluate_quiz_answer(
            quiz=quiz,
            selected_answer=selected_answer,
        )

    except Exception:

        st.error("Unable to evaluate the quiz answer.")
        return

    # Store the result before attempting database persistence.
    st.session_state["quiz_result"] = result

    st.session_state["quiz_selected_answer"] = selected_answer

    try:

        memory_service.record_learning_activity(
            interaction_type="quiz",
            topic=st.session_state["active_quiz_topic"],
            content=(
                f"Selected answer: "
                f"{quiz['options'][selected_answer]}\n"
                f"Correct answer: "
                f"{quiz['options'][result['correct_answer']]}\n"
                f"Explanation: {result['explanation']}"
            ),
            score=result["score"],
        )

    except Exception:

        st.session_state["quiz_history_save_failed"] = True


def render_quiz_result() -> None:
    """Display the evaluated answer and explanation."""

    result = st.session_state.get("quiz_result")

    if result is None:
        return

    quiz = st.session_state["current_quiz"]

    if result["is_correct"]:

        st.success(
            "Correct answer! Great work."
        )

    else:

        st.warning(
            "Not quite. Every attempt helps you learn."
        )

    st.metric(
        "Score",
        f"{result['score']} / 1",
    )

    correct_index = result["correct_answer"]

    st.write(
        "**Correct Answer:** "
        f"{chr(65 + correct_index)}. "
        f"{quiz['options'][correct_index]}"
    )

    st.write(
        "**Explanation:** "
        f"{result['explanation']}"
    )

    if st.session_state.get("quiz_history_save_failed"):

        st.warning(
            "Your quiz was evaluated, but "
            "the result could not be saved."
        )


def render_active_quiz() -> None:
    """Render the active quiz and its answer controls."""

    if not has_active_quiz(st.session_state):
        return

    quiz = st.session_state["current_quiz"]

    difficulty = st.session_state.get("quiz_difficulty")

    locked = is_quiz_answer_locked(st.session_state)

    with st.container(border=True):

        if difficulty:

            st.info(
                "Adaptive Quiz Difficulty: "
                f"{difficulty.capitalize()}"
            )

        st.subheader("Quiz Question")

        st.write(quiz["question"])

        if "quiz_answer_widget" not in st.session_state:

            st.session_state["quiz_answer_widget"] = (
                st.session_state.get("quiz_selected_answer")
            )

        st.radio(
            "Choose your answer:",
            options=range(4),
            format_func=lambda index: (
                f"{chr(65 + index)}. "
                f"{quiz['options'][index]}"
            ),
            index=None,
            key="quiz_answer_widget",
            disabled=locked,
            on_change=remember_selected_answer,
        )

        st.button(
            "Submit Answer",
            type="primary",
            disabled=locked,
            on_click=lambda: submit_answer(
                st.session_state.get("quiz_answer_widget")
            ),
        )

        render_quiz_result()

    st.button(
        "Reset Quiz",
        on_click=reset_quiz,
    )


def render() -> None:
    """Render the adaptive quiz center."""

    st.header("📝 Quiz Center")

    st.write(
        "Practise topics from your lecture notes "
        "with personalized multiple-choice questions."
    )

    if not has_searchable_document(st.session_state):

        st.info(
            "Upload a readable PDF in Study Documents "
            "before generating a quiz."
        )

        return

    st.caption(
        "Active document: "
        + st.session_state.get(
            "pdf_filename",
            "Lecture notes",
        )
    )

    topic = st.text_input(
        "Enter a topic from your lecture notes:",
        placeholder="Example: primary key",
        key="quiz_topic",
    )

    if st.button("Generate Quiz"):

        generate_quiz(topic)

    render_active_quiz()

if __name__ == "__main__":
    render()
