"""Integration tests for intelligent practice duplicate detection."""

from ui.quiz_session import (
    start_session,
    register_question,
    is_duplicate_question,
    record_answer,
    get_session,
    get_session_summary,
)


def prepare_session(question):

    state = {}

    start_session(
        state,
        topic="Search Algorithms",
        total_questions=5,
    )

    assert register_question(state, question)

    assert record_answer(
        state,
        {"score": 1},
    )

    return state


def test_rephrased_duplicate_rejected():

    state = prepare_session(
        "Which data structure is used by BFS?"
    )

    question = "Which data structure is used by the BFS?"

    assert is_duplicate_question(state, question)

    assert not register_question(state, question)


def test_distinct_algorithm_accepted():

    state = prepare_session(
        "Which data structure is used by BFS?"
    )

    question = "Which data structure is used by DFS?"

    assert not is_duplicate_question(state, question)

    assert register_question(state, question)


def test_astar_alias_duplicate_rejected():

    state = prepare_session(
        "What is A* Search?"
    )

    assert not register_question(
        state,
        "What is A-Star Search?",
    )


def test_different_numerical_question_accepted():

    state = prepare_session(
        "Calculate f(n) when g(n) is 5 and h(n) is 3."
    )

    assert register_question(
        state,
        "Calculate f(n) when g(n) is 8 and h(n) is 3.",
    )


def test_duplicate_does_not_change_session_progress():

    state = prepare_session(
        "What is BFS?"
    )

    before = get_session_summary(state)

    assert not register_question(
        state,
        "WHAT IS BFS?",
    )

    after = get_session_summary(state)

    assert before == after

    assert len(get_session(state)["questions"]) == 1


def test_no_active_session():

    assert not is_duplicate_question(
        {},
        "What is BFS?",
    )

    assert not register_question(
        {},
        "What is BFS?",
    )


def test_unanswered_question_prevents_registration():

    state = {}

    start_session(
        state,
        topic="Search Algorithms",
        total_questions=5,
    )

    assert register_question(
        state,
        "What is BFS?",
    )

    assert not register_question(
        state,
        "What is DFS?",
    )


def test_distinct_question_about_same_topic():

    state = prepare_session(
        "Which data structure is used by BFS?"
    )

    assert register_question(
        state,
        "How does BFS explore a graph?",
    )