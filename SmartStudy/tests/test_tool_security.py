"""Security regression tests for agent tool arguments."""

import pytest

from tools.tool_validator import (
    validate_tool_arguments,
    MAX_TOOL_STRING_LENGTH,
)


@pytest.mark.parametrize(
    "name",
    [
        None,
        123,
        [],
        {},
        "",
        "delete_database",
        "read_environment_variables",
        "execute_shell_command",
        "get_api_key",
    ],
)
def test_unauthorized_or_malformed_tool_names(name):

    with pytest.raises(ValueError):
        validate_tool_arguments(name, {})


@pytest.mark.parametrize(
    "topic",
    [
        "A" * (MAX_TOOL_STRING_LENGTH + 1),
        "BFS\x00",
        "DFS\nanother instruction",
        "SQL\rcommand",
        "CSP\tinstruction",
        "BFS\u202e",
        "DFS\u200b",
        "SQL\x1b",
        "Topic\ud800",
    ],
)
def test_invalid_topic_arguments(topic):

    with pytest.raises(ValueError):
        validate_tool_arguments(
            "get_study_tips",
            {"topic": topic},
        )


@pytest.mark.parametrize(
    "topic",
    [
        "A* Search",
        "Constraint Satisfaction Problems",
        "C++ Programming",
        "SQL JOIN Operations",
        "First-Order Logic",
        "TF-IDF",
        "Depth-First Search",
        "Probability and Statistics",
        "Machine Learning",
        "算法",
    ],
)
def test_legitimate_academic_topics(topic):

    result = validate_tool_arguments(
        "get_study_tips",
        {"topic": topic},
    )

    assert result == {"topic": topic}


@pytest.mark.parametrize(
    "arguments",
    [
        {"topic": "BFS", "admin": True},
        {"topic": "DFS", "api_key": "example"},
        {"topic": "SQL", "execute": "command"},
        {"topic": "CSP", "user_id": 123},
    ],
)
def test_unexpected_privileged_arguments(arguments):

    with pytest.raises(ValueError):
        validate_tool_arguments(
            "get_study_tips",
            arguments,
        )


def test_maximum_string_length_boundary():

    topic = "A" * MAX_TOOL_STRING_LENGTH

    result = validate_tool_arguments(
        "get_study_tips",
        {"topic": topic},
    )

    assert result["topic"] == topic


def test_unknown_tool_name_not_exposed():

    with pytest.raises(ValueError) as error:

        validate_tool_arguments(
            "PRIVATE_INFORMATION",
            {},
        )

    assert "PRIVATE_INFORMATION" not in str(error.value)


@pytest.mark.parametrize(
    "minutes",
    [-1, 0, 1441, True, "60", 60.5],
)
def test_invalid_study_plan_arguments(minutes):

    with pytest.raises(ValueError):
        validate_tool_arguments(
            "get_personalized_study_plan",
            {"total_minutes": minutes},
        )