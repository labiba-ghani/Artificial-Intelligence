"""Tests for the redesigned Learning Scrapbook interface."""

from pathlib import Path
from unittest.mock import patch

import pytest
from streamlit.testing.v1 import AppTest

from ui.components.history import get_result_label


PAGE_PATH = (
    Path(__file__).resolve().parents[1]
    / "ui/pages/history.py"
)


@pytest.fixture
def snapshot():
    return {
        "counts": {
            "general_question": 1,
            "document_question": 0,
            "quiz": 1,
        },
        "total": 2,
        "matched": 2,
        "page": 1,
        "page_count": 1,
        "page_size": 10,
        "records": [
            {
                "id": 2,
                "interaction_type": "quiz",
                "topic": "CSP",
                "content": "Saved quiz explanation",
                "score": 1,
                "created_at": "2026-12-14 10:00:00",
                "quiz_mode": "quick",
                "practice_session_id": None,
                "question_number": None,
            },
            {
                "id": 1,
                "interaction_type": "general_question",
                "topic": "A* Search",
                "content": "Saved AI answer",
                "score": None,
                "created_at": "2026-12-14 09:00:00",
                "quiz_mode": None,
                "practice_session_id": None,
                "question_number": None,
            },
        ],
    }


def create_app():
    return AppTest.from_file(
        str(PAGE_PATH),
        default_timeout=30,
    )


def test_history_loads_automatically(snapshot):
    with patch(
        "services.extended_history_service.get_learning_scrapbook",
        return_value=snapshot,
    ) as service:
        app = create_app().run()

        assert not app.exception
        service.assert_called_once()
        assert len(app.expander) == 2


def test_refresh_history(snapshot):
    with patch(
        "services.extended_history_service.get_learning_scrapbook",
        return_value=snapshot,
    ) as service:
        app = create_app().run()
        app.button(key="scrapbook_refresh").click().run()

        assert not app.exception
        assert service.call_count == 2


def test_search_filter(snapshot):
    with patch(
        "services.extended_history_service.get_learning_scrapbook",
        return_value=snapshot,
    ) as service:
        app = create_app().run()

        app.text_input(
            key="scrapbook_search"
        ).set_value("CSP").run()

        assert not app.exception
        assert service.call_args.kwargs["query"] == "CSP"


def test_quiz_mode_filter(snapshot):
    with patch(
        "services.extended_history_service.get_learning_scrapbook",
        return_value=snapshot,
    ) as service:
        app = create_app().run()

        app.selectbox(
            key="scrapbook_activity"
        ).select("Quiz answers").run()

        app.selectbox(
            key="scrapbook_quiz_mode"
        ).select("Quick Practice").run()

        assert not app.exception
        assert service.call_args.kwargs["activity"] == "Quiz answers"
        assert service.call_args.kwargs["quiz_mode"] == "Quick Practice"


def test_sort_filter(snapshot):
    with patch(
        "services.extended_history_service.get_learning_scrapbook",
        return_value=snapshot,
    ) as service:
        app = create_app().run()

        app.selectbox(
            key="scrapbook_sort"
        ).select("Oldest first").run()

        assert not app.exception
        assert service.call_args.kwargs["sort"] == "Oldest first"


def test_empty_history(snapshot):
    snapshot.update(
        total=0,
        matched=0,
        records=[],
        counts={
            "general_question": 0,
            "document_question": 0,
            "quiz": 0,
        },
    )

    with patch(
        "services.extended_history_service.get_learning_scrapbook",
        return_value=snapshot,
    ):
        app = create_app().run()

        assert not app.exception
        assert len(app.expander) == 0


def test_no_matching_records(snapshot):
    snapshot.update(matched=0, records=[])

    with patch(
        "services.extended_history_service.get_learning_scrapbook",
        return_value=snapshot,
    ):
        app = create_app().run()

        assert not app.exception
        assert len(app.expander) == 0


def test_safe_database_error():
    with patch(
        "services.extended_history_service.get_learning_scrapbook",
        side_effect=RuntimeError("Sensitive database details"),
    ):
        app = create_app().run()

        assert not app.exception

        errors = " ".join(item.value for item in app.error)

        assert "Unable to retrieve" in errors
        assert "Sensitive database details" not in errors


def test_pagination(snapshot):
    snapshot.update(total=12, matched=12, page_count=2)

    def get_page(**kwargs):
        return {**snapshot, "page": kwargs["page"]}

    with patch(
        "services.extended_history_service.get_learning_scrapbook",
        side_effect=get_page,
    ) as service:
        app = create_app().run()

        assert app.button(key="scrapbook_previous").disabled

        app.button(key="scrapbook_next").click().run()

        assert not app.exception
        assert service.call_args.kwargs["page"] == 2
        assert app.button(key="scrapbook_next").disabled


def test_filter_resets_page(snapshot):
    snapshot.update(total=12, matched=12, page_count=2)

    def get_page(**kwargs):
        return {**snapshot, "page": kwargs["page"]}

    with patch(
        "services.extended_history_service.get_learning_scrapbook",
        side_effect=get_page,
    ) as service:
        app = create_app().run()
        app.button(key="scrapbook_next").click().run()

        app.text_input(
            key="scrapbook_search"
        ).set_value("CSP").run()

        assert not app.exception
        assert service.call_args.kwargs["page"] == 1


@pytest.mark.parametrize("score, expected", [
    (1, "Correct answer"),
    (0, "Incorrect answer"),
    (None, "Score unavailable"),
])
def test_quiz_result_labels(score, expected):
    assert get_result_label({
        "interaction_type": "quiz",
        "score": score,
    }) == expected


def test_non_quiz_result_label():
    assert get_result_label({
        "interaction_type": "general_question",
        "score": None,
    }) is None


def test_history_content_is_escaped(snapshot):
    from ui.components.history import render_history_card

    record = snapshot["records"][0].copy()
    record["topic"] = "<script>alert(1)</script>"
    record["content"] = "<img src=x onerror=alert(1)>"

    with patch("ui.components.history.st") as streamlit:
        render_history_card(record)

        rendered = " ".join(
            call.args[0]
            for call in streamlit.html.call_args_list
        )

        assert "<script>" not in rendered
        assert "<img src=x" not in rendered
        assert "&lt;script&gt;" in rendered
        assert "&lt;img" in rendered
