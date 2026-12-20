"""Adaptive quiz generation and evaluation interface."""

from ui.components.math_formatting import format_math_markdown

import streamlit as st

from services import (
    adaptive_quiz_service,
    quiz_service,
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

from ui.quiz_persistence import (
    initialize_attempt,
    start_persistent_session,
    persist_answer,
    has_pending_answer,
    prepare_quiz_reset,
)

from ui.theme import load_stylesheet

from ui.revision_navigation import (
    get_revision_request,
    consume_revision_request,
)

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


def reset_quiz() -> bool:
    """Reset quiz progress without removing the document."""

    if not prepare_quiz_reset(st.session_state):
        st.warning(
            "Unable to reset practice. Save any pending "
            "answer or try again."
        )
        return False

    clear_quiz_state(st.session_state)

    st.session_state.pop("quiz_answer_widget", None)

    return True


def reset_current_question() -> None:
    """Clear the current question without ending practice."""

    for key in (
        "current_quiz",
        "quiz_result",
        "quiz_selected_answer",
        "active_quiz_topic",
        "quiz_difficulty",
        "quiz_history_save_failed",
        "quiz_attempt_id",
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

    if has_pending_answer(st.session_state):
        st.warning("Save your current answer first.")
        return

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

            generation_options = {}

            if continuous:
                session = get_session(st.session_state)

                if session and session["questions"]:
                    generation_options["previous_questions"] = list(
                        session["questions"]
                    )

            quiz = (
                adaptive_quiz_service.generate_adaptive_quiz_from_pdf(
                    chunks=st.session_state["pdf_chunks"],
                    topic=topic,
                    provider=get_provider(st.session_state),
                    **generation_options,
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
                if not reset_quiz():
                    return

            initialize_attempt(st.session_state)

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

    persist_answer(st.session_state)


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

    st.markdown(
        "**Correct Answer:** "
        f"{chr(65 + correct_index)}. "
        + format_math_markdown(quiz["options"][correct_index])
    )

    st.markdown(
        "**Explanation:** "
        + format_math_markdown(result["explanation"])
    )

    if st.session_state.get("quiz_history_save_failed"):

        st.warning(
            "Your quiz was evaluated, but "
            "the result could not be saved."
        )

        st.button(
            "Retry Saving Answer",
            key="quiz_retry_save",
            on_click=lambda: persist_answer(
                st.session_state
            ),
            type="primary",
        )


def render_active_quiz() -> None:
    """Render the active quiz and its answer controls."""

    if not has_active_quiz(st.session_state):
        return

    quiz = st.session_state["current_quiz"]

    difficulty = st.session_state.get("quiz_difficulty")

    locked = is_quiz_answer_locked(st.session_state)

    with st.container(key="ss_quiz_question"):

        render_question_heading(
            topic=st.session_state.get(
                "active_quiz_topic",
                "Practice",
            ),
            difficulty=difficulty,
            locked=locked,
        )

        st.subheader("Quiz Question")

        st.markdown(format_math_markdown(quiz["question"]))

        if "quiz_answer_widget" not in st.session_state:

            st.session_state["quiz_answer_widget"] = (
                st.session_state.get("quiz_selected_answer")
            )

        st.radio(
            "Choose your answer:",
            options=range(4),
            format_func=lambda index: (
                f"{chr(65 + index)}. "
                + format_math_markdown(quiz["options"][index])
            ),
            index=None,
            key="quiz_answer_widget",
            disabled=locked,
            on_change=remember_selected_answer,
        )

        st.button(
            "Submit Answer",
            type="primary",
            width="stretch",
            disabled=(
                locked
                or st.session_state.get("quiz_answer_widget") is None
            ),
            on_click=lambda: submit_answer(
                st.session_state.get("quiz_answer_widget")
            ),
        )

        render_quiz_result()

    if (
        locked
        and not has_session(st.session_state)
        and not has_pending_answer(st.session_state)
    ):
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
            disabled=has_pending_answer(st.session_state),
            on_click=reset_quiz,
        )


def render_session_progress() -> None:
    """Display the current practice session progress."""

    summary = get_session_summary(st.session_state)

    if has_pending_answer(st.session_state):
        summary = summary.copy()

        result = st.session_state.get("quiz_result")

        if result is not None and summary["answered"] > 0:
            summary["answered"] -= 1

            if result["score"] == 1:
                summary["correct"] -= 1
            else:
                summary["incorrect"] -= 1

            summary["remaining"] = (
                summary["total_questions"] - summary["answered"]
            )

            summary["progress"] = (
                summary["answered"] / summary["total_questions"]
            )

            summary["accuracy"] = (
                summary["correct"] / summary["answered"] * 100
                if summary["answered"] else 0
            )

            summary["completed"] = False

        st.warning(
            "Your latest answer has been evaluated but is not "
            "saved yet. Retry saving to update your progress."
        )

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

    if has_pending_answer(st.session_state):
        return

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

    if st.session_state.get("quiz_end_confirmation"):

        st.warning(
            "End this practice session? Your saved answers "
            "will remain in your learning history."
        )

        confirm, cancel = st.columns(2)

        with confirm:
            if st.button(
                "Confirm End Session",
                key="quiz_confirm_end",
                type="primary",
            ):
                if reset_quiz():
                    st.session_state.pop(
                        "quiz_end_confirmation", None
                    )
                    st.rerun()

        with cancel:
            if st.button(
                "Continue Practice",
                key="quiz_cancel_end",
            ):
                st.session_state.pop(
                    "quiz_end_confirmation", None
                )
                st.rerun()

    else:
        if st.button(
            "End Practice Session",
            key="quiz_request_end",
        ):
            st.session_state["quiz_end_confirmation"] = True
            st.rerun()


def render() -> None:
    """Render the Practice Notebook."""

    load_stylesheet("quizzes.css")

    render_quiz_header()

    revision_request = get_revision_request(
        st.session_state,
        "quizzes",
    )

    if revision_request is not None:

        if not has_searchable_document(st.session_state):
            st.info(
                "Your recommended topic is ready. "
                "Upload a readable PDF in Study Documents, "
                "then return to Quiz Center."
            )

        elif (
            has_session(st.session_state)
            or has_pending_answer(st.session_state)
            or has_active_quiz(st.session_state)
        ):
            st.info(
                "A recommended topic is waiting. "
                "Finish or reset your existing practice "
                "before preparing the new topic."
            )

        else:
            request = consume_revision_request(
                st.session_state,
                "quizzes",
            )

            st.session_state["quiz_topic"] = (
                request["topic"]
            )

            st.info(
                "Your recommended topic is ready. "
                "Choose a practice mode and generate "
                "questions when you are ready."
            )

        if get_revision_request(
            st.session_state,
            "quizzes",
        ) is not None:

            if st.button(
                "Dismiss recommended topic",
                key="dismiss_compass_quiz_request",
            ):
                consume_revision_request(
                    st.session_state,
                    "quizzes",
                )
                st.rerun()

    if not has_searchable_document(st.session_state):
        render_quiz_empty_state()
        return

    if has_session(st.session_state):
        render_continuous_session()
        return

    if has_pending_answer(st.session_state):
        render_active_quiz()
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
                    if not reset_quiz():
                        return

                    try:
                        start_persistent_session(
                            st.session_state,
                            topic,
                            total_questions,
                        )
                    except Exception:
                        st.error(
                            "Unable to start the practice session. "
                            "Please try again."
                        )
                        return

                    start_session(
                        st.session_state,
                        topic,
                        total_questions,
                    )

                    generate_quiz(topic, continuous=True)

                    loading.empty()
                    render_continuous_session()
                    return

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
