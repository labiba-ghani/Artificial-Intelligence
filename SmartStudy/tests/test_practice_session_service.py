"""Validation tests for the practice session service."""

from unittest.mock import patch

import pytest

from services import practice_session_service as service


def test_start_valid_session():
    with patch.object(
        service.repository,
        "create_session",
        return_value=10,
    ) as create:
        result = service.start_practice_session(" AI ", 5)

        assert result == 10
        create.assert_called_once_with("AI", 5)


@pytest.mark.parametrize("topic", ["", " ", None, 123])
def test_invalid_topic(topic):
    with pytest.raises(ValueError):
        service.start_practice_session(topic, 5)


@pytest.mark.parametrize(
    "length", [0, -1, 3, 25, True, "5", 5.0]
)
def test_invalid_session_length(length):
    with pytest.raises(ValueError):
        service.start_practice_session("AI", length)


@pytest.mark.parametrize(
    "session_id", [0, -1, True, None, "1"]
)
def test_invalid_session_id(session_id):
    with pytest.raises(ValueError):
        service.record_session_answer(
            session_id, 1, "Answer", 1
        )


@pytest.mark.parametrize(
    "number", [0, -1, True, None, "1"]
)
def test_invalid_question_number(number):
    with pytest.raises(ValueError):
        service.record_session_answer(
            1, number, "Answer", 1
        )


@pytest.mark.parametrize(
    "score", [-1, 2, True, False, None, "1", 1.0]
)
def test_invalid_score(score):
    with pytest.raises(ValueError):
        service.record_session_answer(
            1, 1, "Answer", score
        )


@pytest.mark.parametrize("content", ["", " ", None, 123])
def test_invalid_content(content):
    with pytest.raises(ValueError):
        service.record_session_answer(
            1, 1, content, 1
        )


def test_record_valid_session_answer():
    with patch.object(
        service.repository,
        "save_session_answer",
        return_value=20,
    ) as save:
        result = service.record_session_answer(
            1, 2, " Answer ", 0
        )

        assert result == 20
        save.assert_called_once_with(
            1, 2, "Answer", 0
        )


def test_session_performance_calculation():
    with patch.object(
        service.repository,
        "get_session",
        return_value={
            "id": 1,
            "total_questions": 10,
            "answered": 4,
            "correct": 3,
            "status": "active",
        },
    ):
        result = service.get_practice_session(1)

        assert result["incorrect"] == 1
        assert result["remaining"] == 6
        assert result["accuracy"] == 75.0
        assert result["progress"] == 0.4


def test_empty_session_performance():
    with patch.object(
        service.repository,
        "get_session",
        return_value={
            "id": 1,
            "total_questions": 5,
            "answered": 0,
            "correct": 0,
        },
    ):
        result = service.get_practice_session(1)

        assert result["accuracy"] == 0.0
        assert result["progress"] == 0.0
        assert result["remaining"] == 5


def test_missing_session():
    with patch.object(
        service.repository,
        "get_session",
        return_value=None,
    ):
        assert service.get_practice_session(999) is None


def test_end_session():
    with patch.object(
        service.repository,
        "abandon_session",
        return_value=True,
    ) as abandon:
        assert service.end_practice_session(1) is True
        abandon.assert_called_once_with(1)


def test_record_quick_practice():
    with patch.object(
        service.repository,
        "save_quick_practice_answer",
        return_value=30,
    ) as save:
        result = service.record_quick_practice_answer(
            " AI ", " Answer ", 1
        )

        assert result == 30
        save.assert_called_once_with("AI", "Answer", 1)


def test_quick_practice_invalid_score():
    with pytest.raises(ValueError):
        service.record_quick_practice_answer(
            "AI", "Answer", 2
        )
