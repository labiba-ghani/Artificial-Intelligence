"""Integration tests for the SmartStudy Practice Notebook."""

from pathlib import Path
from unittest.mock import Mock

import pytest
from streamlit.testing.v1 import AppTest

from services import (
    adaptive_quiz_service,
    analytics_service,
    memory_service,
    recommendation_service,
)

from database import db_manager
from services import practice_session_service

from ui.quiz_session import get_session_summary


APP_PATH = Path(__file__).resolve().parents[1] / "app.py"


def make_quiz(number=1):
    return {
        "question": f"Search algorithm question {number}?",
        "options": [
            "Breadth-first search",
            "Depth-first search",
            "A* Search",
            "Uniform-cost search",
        ],
        "correct_answer": 2,
        "explanation": "A* combines path cost and heuristic estimates.",
    }


def find_button(app, label):
    return next(
        button for button in app.button
        if button.label == label
    )


def assert_no_exceptions(app):
    assert not app.exception, [
        element.value for element in app.exception
    ]


@pytest.fixture
def environment(monkeypatch, tmp_path):

    monkeypatch.setattr(
        db_manager,
        "DATABASE_PATH",
        tmp_path / "quiz_test.db",
    )

    db_manager.initialize_database()

    generator = Mock(return_value=make_quiz())
    quick_save = practice_session_service.record_quick_practice_answer
    session_save = practice_session_service.record_session_answer

    def save_answer(**kwargs):
        if "session_id" in kwargs:
            return session_save(**kwargs)

        return quick_save(**kwargs)

    memory = Mock(side_effect=save_answer)
    difficulty = Mock(return_value="easy")

    monkeypatch.setattr(
        adaptive_quiz_service,
        "generate_adaptive_quiz_from_pdf",
        generator,
    )

    monkeypatch.setattr(
        adaptive_quiz_service,
        "get_topic_quiz_difficulty",
        difficulty,
    )

    monkeypatch.setattr(
        practice_session_service,
        "record_quick_practice_answer",
        memory,
    )

    monkeypatch.setattr(
        practice_session_service,
        "record_session_answer",
        memory,
    )

    monkeypatch.setattr(
        memory_service,
        "retrieve_learning_history",
        lambda *args, **kwargs: [],
    )

    monkeypatch.setattr(
        analytics_service,
        "get_quiz_performance_summary",
        lambda: {
            "total_quizzes": 0,
            "correct_answers": 0,
            "incorrect_answers": 0,
            "accuracy": 0.0,
        },
    )

    monkeypatch.setattr(
        analytics_service,
        "get_learning_activity_summary",
        lambda: {
            "general_questions": 0,
            "document_questions": 0,
            "quizzes": 0,
            "total_interactions": 0,
        },
    )

    monkeypatch.setattr(
        analytics_service,
        "get_quiz_performance_trend",
        lambda: [],
    )

    monkeypatch.setattr(
        recommendation_service,
        "get_display_recommendations",
        lambda: [],
    )

    app = AppTest.from_file(
        str(APP_PATH),
        default_timeout=30,
    ).run()

    assert_no_exceptions(app)

    return app, generator, memory, difficulty


def open_quizzes(app, with_document=True):

    if with_document:
        app.session_state["pdf_file_id"] = "test-pdf"

        app.session_state["pdf_filename"] = "AI Notes.pdf"

        app.session_state["pdf_data"] = {
            "has_text": True,
            "page_count": 1,
            "full_text": "Search algorithms",
            "pages": [],
        }

        app.session_state["pdf_chunks"] = [
            {
                "chunk_id": 1,
                "page_number": 1,
                "text": "A* combines path cost and heuristic estimates.",
            }
        ]

        app.session_state["pdf_retriever"] = object()

    app.switch_page("ui/pages/quizzes.py").run()

    assert_no_exceptions(app)

    return app


def generate_quick_quiz(app):

    app.text_input(key="quiz_topic").set_value(
        "A* Search"
    ).run()

    find_button(app, "Generate Quiz").click().run()

    assert_no_exceptions(app)


def start_practice(app, length=5):

    app.radio(key="quiz_practice_mode").set_value(
        "Practice Session"
    ).run()

    app.selectbox(key="quiz_session_length").set_value(
        length
    ).run()

    app.text_input(key="quiz_topic").set_value(
        "A* Search"
    ).run()

    find_button(app, "Generate Quiz").click().run()

    assert_no_exceptions(app)


def submit_answer(app, index):

    app.radio(key="quiz_answer_widget").set_value(
        index
    ).run()

    find_button(app, "Submit Answer").click().run()

    assert_no_exceptions(app)


def test_requires_readable_document(environment):

    app, generator, _, _ = environment

    open_quizzes(app, with_document=False)

    assert any(
        "Upload a readable PDF" in item.value
        for item in app.info
    )

    generator.assert_not_called()


def test_blank_topic_does_not_generate(environment):

    app, generator, _, _ = environment

    open_quizzes(app)

    find_button(app, "Generate Quiz").click().run()

    assert_no_exceptions(app)

    generator.assert_not_called()

    assert any(
        "topic" in item.value.lower()
        for item in app.warning
    )


def test_quick_practice_generation(environment):

    app, generator, _, difficulty = environment

    open_quizzes(app)
    generate_quick_quiz(app)

    assert app.session_state["current_quiz"] == make_quiz()

    assert app.session_state["active_quiz_topic"] == "A* Search"

    assert app.session_state["quiz_difficulty"] == "easy"

    generator.assert_called_once()

    difficulty.assert_called_once()


@pytest.mark.parametrize(
    "selected, expected_score",
    [(2, 1), (0, 0)],
)
def test_quick_practice_evaluation(
    environment,
    selected,
    expected_score,
):

    app, _, memory, _ = environment

    open_quizzes(app)
    generate_quick_quiz(app)

    submit_answer(app, selected)

    assert app.session_state["quiz_result"]["score"] == expected_score

    assert app.radio(key="quiz_answer_widget").disabled

    assert find_button(app, "Submit Answer").disabled

    memory.assert_called_once()

    assert memory.call_args.kwargs["score"] == expected_score


def test_rerun_does_not_duplicate_history(environment):

    app, _, memory, _ = environment

    open_quizzes(app)
    generate_quick_quiz(app)
    submit_answer(app, 2)

    app.run()
    app.run()

    assert_no_exceptions(app)

    memory.assert_called_once()


def test_generate_another_question(environment):

    app, generator, memory, _ = environment

    generator.side_effect = [
        make_quiz(1),
        make_quiz(2),
    ]

    open_quizzes(app)
    generate_quick_quiz(app)
    submit_answer(app, 2)

    find_button(
        app,
        "Generate Another Question",
    ).click().run()

    assert_no_exceptions(app)

    assert app.session_state["current_quiz"] == make_quiz(2)

    assert not app.radio(key="quiz_answer_widget").disabled

    assert generator.call_count == 2

    memory.assert_called_once()


def test_reset_preserves_document(environment):

    app, _, _, _ = environment

    open_quizzes(app)
    generate_quick_quiz(app)

    find_button(app, "Reset Quiz").click().run()

    assert_no_exceptions(app)

    assert "current_quiz" not in app.session_state

    assert app.session_state["pdf_filename"] == "AI Notes.pdf"


def test_practice_session_initialization(environment):

    app, generator, _, _ = environment

    open_quizzes(app)
    start_practice(app)

    summary = get_session_summary(app.session_state)

    assert summary["total_questions"] == 5
    assert summary["answered"] == 0
    assert summary["question_number"] == 1

    generator.assert_called_once()


def test_session_progress(environment):

    app, generator, memory, _ = environment

    generator.side_effect = [
        make_quiz(1),
        make_quiz(2),
    ]

    open_quizzes(app)
    start_practice(app)

    submit_answer(app, 2)

    summary = get_session_summary(app.session_state)

    assert summary["answered"] == 1
    assert summary["correct"] == 1
    assert summary["remaining"] == 4

    find_button(app, "Next Question").click().run()

    assert_no_exceptions(app)

    assert app.session_state["current_quiz"] == make_quiz(2)

    submit_answer(app, 0)

    summary = get_session_summary(app.session_state)

    assert summary["answered"] == 2
    assert summary["correct"] == 1
    assert summary["incorrect"] == 1
    assert summary["accuracy"] == 50

    assert memory.call_count == 2


def test_duplicate_question_preserves_progress(environment):

    app, generator, memory, _ = environment

    generator.side_effect = [
        make_quiz(1),
        make_quiz(1),
        make_quiz(2),
    ]

    open_quizzes(app)
    start_practice(app)
    submit_answer(app, 2)

    find_button(app, "Next Question").click().run()

    assert_no_exceptions(app)

    summary = get_session_summary(app.session_state)

    assert summary["answered"] == 1
    assert summary["question_number"] == 1

    assert app.session_state["current_quiz"] == make_quiz(1)

    memory.assert_called_once()

    find_button(app, "Next Question").click().run()

    assert_no_exceptions(app)

    assert app.session_state["current_quiz"] == make_quiz(2)


def test_generation_failure_preserves_progress(environment):

    app, generator, memory, _ = environment

    generator.side_effect = [
        make_quiz(1),
        RuntimeError("Private provider error"),
        make_quiz(2),
    ]

    open_quizzes(app)
    start_practice(app)
    submit_answer(app, 2)

    find_button(app, "Next Question").click().run()

    assert_no_exceptions(app)

    summary = get_session_summary(app.session_state)

    assert summary["answered"] == 1
    assert summary["correct"] == 1

    assert app.session_state["current_quiz"] == make_quiz(1)

    assert all(
        "Private provider error" not in item.value
        for item in app.error
    )

    memory.assert_called_once()

    find_button(app, "Next Question").click().run()

    assert_no_exceptions(app)

    assert app.session_state["current_quiz"] == make_quiz(2)


def test_session_survives_navigation(environment):

    app, _, memory, _ = environment

    open_quizzes(app)
    start_practice(app)
    submit_answer(app, 2)

    app.switch_page("ui/pages/home.py").run()
    app.switch_page("ui/pages/quizzes.py").run()

    assert_no_exceptions(app)

    summary = get_session_summary(app.session_state)

    assert summary["answered"] == 1
    assert summary["correct"] == 1

    assert app.radio(key="quiz_answer_widget").disabled

    memory.assert_called_once()


def test_complete_five_question_session(environment):

    app, generator, memory, _ = environment

    generator.side_effect = [
        make_quiz(number)
        for number in range(1, 6)
    ]

    open_quizzes(app)
    start_practice(app)

    for index, answer in enumerate([2, 0, 2, 2, 0]):

        submit_answer(app, answer)

        if index < 4:
            find_button(
                app,
                "Next Question",
            ).click().run()

            assert_no_exceptions(app)

    summary = get_session_summary(app.session_state)

    assert summary["completed"]
    assert summary["answered"] == 5
    assert summary["correct"] == 3
    assert summary["incorrect"] == 2
    assert summary["accuracy"] == 60

    assert memory.call_count == 5
    assert generator.call_count == 5

    assert not any(
        button.label == "Next Question"
        for button in app.button
    )

    assert any(
        metric.label == "Final Score"
        and metric.value == "3 / 5"
        for metric in app.metric
    )

    find_button(
        app,
        "Start Another Session",
    ).click().run()

    assert_no_exceptions(app)

    assert "quiz_practice_session" not in app.session_state


def test_end_session_preserves_saved_history(environment):

    app, _, memory, _ = environment

    open_quizzes(app)
    start_practice(app)
    submit_answer(app, 2)

    find_button(
        app,
        "End Practice Session",
    ).click().run()

    find_button(
        app,
        "Confirm End Session",
    ).click().run()

    assert_no_exceptions(app)

    assert "quiz_practice_session" not in app.session_state

    assert "current_quiz" not in app.session_state

    assert app.session_state["pdf_filename"] == "AI Notes.pdf"

    memory.assert_called_once()


def test_history_failure_does_not_erase_score(environment):

    app, _, memory, _ = environment

    memory.side_effect = RuntimeError("Database unavailable")

    open_quizzes(app)
    start_practice(app)
    submit_answer(app, 2)

    summary = get_session_summary(app.session_state)

    assert summary["answered"] == 1
    assert summary["correct"] == 1

    assert app.session_state["quiz_history_save_failed"]

    assert app.radio(key="quiz_answer_widget").disabled

    memory.assert_called_once()


def test_quick_practice_database_classification(environment):
    app, _, memory, _ = environment

    open_quizzes(app)
    generate_quick_quiz(app)
    submit_answer(app, 2)

    with db_manager.get_database_connection() as connection:
        rows = connection.execute("""
            SELECT quiz_mode, practice_session_id,
                   question_number, attempt_id, score
            FROM learning_history
            WHERE interaction_type = 'quiz'
        """).fetchall()

    assert len(rows) == 1

    mode, session_id, number, attempt_id, score = rows[0]

    assert mode == "quick"
    assert session_id is None
    assert number is None
    assert attempt_id
    assert score == 1

    app.run()
    app.run()

    assert len(db_manager.get_all_quiz_records()) == 1
    memory.assert_called_once()


def test_practice_session_database_classification(environment):
    app, _, memory, _ = environment

    open_quizzes(app)
    start_practice(app)

    session_id = app.session_state["quiz_database_session_id"]

    submit_answer(app, 2)

    session = practice_session_service.get_practice_session(
        session_id
    )

    assert session["status"] == "active"
    assert session["answered"] == 1
    assert session["correct"] == 1

    with db_manager.get_database_connection() as connection:
        rows = connection.execute("""
            SELECT quiz_mode, practice_session_id,
                   question_number, score
            FROM learning_history
            WHERE interaction_type = 'quiz'
        """).fetchall()

    assert rows == [("session", session_id, 1, 1)]

    find_button(
        app,
        "End Practice Session",
    ).click().run()

    find_button(
        app,
        "Confirm End Session",
    ).click().run()

    assert_no_exceptions(app)

    session = practice_session_service.get_practice_session(
        session_id
    )

    assert session["status"] == "abandoned"
    assert session["answered"] == 1
    assert session["correct"] == 1

    memory.assert_called_once()


def test_failed_save_blocks_advancement_and_allows_retry(environment):
    app, _, memory, _ = environment

    original_save = memory.side_effect

    open_quizzes(app)
    start_practice(app)

    session_id = app.session_state["quiz_database_session_id"]

    memory.side_effect = RuntimeError("Database unavailable")

    submit_answer(app, 2)

    assert app.session_state["quiz_history_save_failed"]
    assert app.session_state["quiz_result"]["score"] == 1

    session = practice_session_service.get_practice_session(
        session_id
    )

    assert session["answered"] == 0

    assert not any(
        button.label == "Next Question"
        for button in app.button
    )

    memory.side_effect = original_save

    find_button(
        app,
        "Retry Saving Answer",
    ).click().run()

    assert_no_exceptions(app)

    assert not app.session_state["quiz_history_save_failed"]

    session = practice_session_service.get_practice_session(
        session_id
    )

    assert session["answered"] == 1
    assert session["correct"] == 1

    assert len(db_manager.get_all_quiz_records()) == 1

    assert find_button(app, "Next Question") is not None

def test_submit_requires_answer_selection(environment):
    app, _, memory, _ = environment

    open_quizzes(app)
    generate_quick_quiz(app)

    assert find_button(app, "Submit Answer").disabled

    app.radio(key="quiz_answer_widget").set_value(0).run()

    assert_no_exceptions(app)
    assert not find_button(app, "Submit Answer").disabled
    memory.assert_not_called()


def test_quiz_option_formatting_preserves_data(environment):
    app, generator, _, _ = environment

    quiz = make_quiz()
    quiz["options"][0] = "Action_t"
    generator.return_value = quiz

    open_quizzes(app)
    generate_quick_quiz(app)

    assert_no_exceptions(app)

    assert app.session_state["current_quiz"]["options"][0] == "Action_t"

    assert any(
        "Action\u209c" in option
        for option in app.radio(key="quiz_answer_widget").options
    )
