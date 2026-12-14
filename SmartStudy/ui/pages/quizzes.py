"""Adaptive quiz generation and evaluation interface."""

import streamlit as st

from services import (
    adaptive_quiz_service,
    quiz_service,
    memory_service,
)

from ui.components.quiz import (
    render_quiz_header,
    render_quiz_empty_state,
    render_quiz_setup,
    render_quiz_thinking,
    render_question_heading,
    render_result_artwork,
    render_quiz_idle,
)

from ui.theme import load_stylesheet

from ui.quiz_session import (
    SESSION_LENGTHS,
    start_session,
    get_session,
    has_session,
    register_question,
    record_answer,
    get_session_summary,
    is_session_complete,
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


def reset_current_question() -> None:
    """Clear the current question without ending practice."""

    for key in (
        "current_quiz",
        "quiz_result",
        "quiz_selected_answer",
        "active_quiz_topic",
        "quiz_difficulty",
        "quiz_history_save_failed",
        "quiz_answer_widget",
    ):
        st.session_state.pop(key, None)

def remember_selected_answer() -> None:
    """Preserve an answer selection across page navigation."""

    if not is_quiz_answer_locked(st.session_state):

        st.session_state["quiz_selected_answer"] = (
            st.session_state.get("quiz_answer_widget")
        )


def generate_quiz(topic: str, continuous: bool = False) -> None:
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

            if continuous:
                if not register_question(
                    st.session_state,
                    quiz["question"],
                ):
                    st.warning(
                        "A repeated question was generated. "
                        "Please try again."
                    )
                    return

                reset_current_question()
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

    if has_session(st.session_state):
        if not record_answer(st.session_state, result):
            st.warning("This answer has already been recorded.")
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

    render_result_artwork(result["is_correct"])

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

    with st.container(key="ss_quiz_question"):

        if difficulty:

            st.info(
                "Adaptive Quiz Difficulty: "
                f"{difficulty.capitalize()}"
            )

        render_question_heading(
            topic=st.session_state.get(
                "active_quiz_topic",
                "Practice",
            ),
            difficulty=difficulty,
            locked=locked,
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

    if locked and not has_session(st.session_state):
        st.button(
            "Generate Another Question",
            key="quiz_generate_another",
            type="primary",
            on_click=generate_quiz,
            args=(st.session_state["active_quiz_topic"],),
        )

    if not has_session(st.session_state):
        st.button(
            "Reset Quiz",
            on_click=reset_quiz,
        )


def render_session_progress() -> None:
    """Display the current practice session progress."""

    summary = get_session_summary(st.session_state)

    with st.container(key="ss_quiz_progress"):
        st.subheader("Your practice session")

        st.caption(
            f"{summary['answered']} of "
            f"{summary['total_questions']} questions answered"
        )

        st.progress(summary["progress"])

        columns = st.columns(3)

        columns[0].metric("Correct", summary["correct"])
        columns[1].metric("Incorrect", summary["incorrect"])
        columns[2].metric("Remaining", summary["remaining"])


def render_session_results() -> None:
    """Display the final session results."""

    summary = get_session_summary(st.session_state)

    with st.container(key="ss_quiz_summary"):

        render_result_artwork(summary["accuracy"] >= 80)

        st.subheader("Practice session completed")

        left, right = st.columns(2)

        left.metric(
            "Final Score",
            f"{summary['correct']} / "
            f"{summary['total_questions']}",
        )

        right.metric(
            "Accuracy",
            f"{summary['accuracy']:.1f}%",
        )

        if summary["incorrect"]:
            st.info(
                "Revisit the concepts you found difficult "
                "and keep practising."
            )
        else:
            st.success(
                "Wonderful work! You answered every "
                "question correctly."
            )

        st.button(
            "Start Another Session",
            type="primary",
            on_click=reset_quiz,
            width="stretch",
        )


def render_continuous_session() -> None:
    """Coordinate an active multiple-question session."""

    session = get_session(st.session_state)

    render_session_progress()

    if has_active_quiz(st.session_state):
        render_active_quiz()

    if is_session_complete(st.session_state):
        render_session_results()
        return

    ready = (
        not has_active_quiz(st.session_state)
        or is_quiz_answer_locked(st.session_state)
    )

    if ready:
        st.button(
            "Next Question"
            if has_active_quiz(st.session_state)
            else "Generate Question",
            key="quiz_next_question",
            type="primary",
            width="stretch",
            on_click=generate_quiz,
            args=(session["topic"], True),
        )

    st.button(
        "End Practice Session",
        on_click=reset_quiz,
    )


def render() -> None:
    """Render the Practice Notebook."""

    load_stylesheet("quizzes.css")

    render_quiz_header()

    if not has_searchable_document(st.session_state):
        render_quiz_empty_state()
        return

    if has_session(st.session_state):
        render_continuous_session()
        return

    st.subheader("Prepare your practice session")

    mode = st.radio(
        "Practice mode",
        options=("Quick Practice", "Practice Session"),
        horizontal=True,
        key="quiz_practice_mode",
    )

    total_questions = 5

    if mode == "Practice Session":

        total_questions = st.selectbox(
            "Number of questions",
            options=SESSION_LENGTHS,
            key="quiz_session_length",
        )

        st.caption(
            "Questions are generated progressively. "
            "Your difficulty adapts as you practise."
        )

    topic, submitted = render_quiz_setup(
        filename=st.session_state.get(
            "pdf_filename",
            "Lecture notes",
        ),
        provider=get_provider(st.session_state),
    )

    if submitted:

        if not topic.strip():
            st.warning("Please enter a quiz topic.")

        else:
            loading = st.empty()

            with loading.container():
                render_quiz_thinking()

            try:
                if mode == "Practice Session":
                    reset_quiz()

                    start_session(
                        st.session_state,
                        topic,
                        total_questions,
                    )

                    generate_quiz(topic, continuous=True)

                    st.rerun()

                else:
                    generate_quiz(topic)

            finally:
                loading.empty()

    if has_active_quiz(st.session_state):
        render_active_quiz()
    else:
        render_quiz_idle()


if __name__ == "__main__":
    render()
