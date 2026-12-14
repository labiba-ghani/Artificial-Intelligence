"""Application logic for searchable learning history."""

from database import history_repository


INTERACTION_FILTERS = {
    "All activities": "all",
    "AI Assistant": "general_question",
    "Study Documents": "document_question",
    "Quiz answers": "quiz",
}

QUIZ_MODE_FILTERS = {
    "All quiz modes": "all",
    "Quick Practice": "quick",
    "Practice Sessions": "session",
    "Legacy quizzes": "legacy",
}

SORT_OPTIONS = {
    "Newest first": "newest",
    "Oldest first": "oldest",
}

PAGE_SIZES = (5, 10, 20, 50)


def get_learning_scrapbook(
    query="",
    activity="All activities",
    quiz_mode="All quiz modes",
    sort="Newest first",
    page=1,
    page_size=10,
):
    """Validate history filters and retrieve saved interactions."""

    if not isinstance(query, str) or len(query) > 200:
        raise ValueError("Search must contain at most 200 characters.")

    if activity not in INTERACTION_FILTERS:
        raise ValueError("Invalid activity filter.")

    if quiz_mode not in QUIZ_MODE_FILTERS:
        raise ValueError("Invalid quiz mode filter.")

    if sort not in SORT_OPTIONS:
        raise ValueError("Invalid sort option.")

    if type(page) is not int or page < 1:
        raise ValueError("Invalid page number.")

    if type(page_size) is not int or page_size not in PAGE_SIZES:
        raise ValueError("Invalid page size.")

    if activity != "Quiz answers":
        quiz_mode = "All quiz modes"

    return history_repository.get_history_snapshot(
        query=query.strip(),
        interaction_type=INTERACTION_FILTERS[activity],
        quiz_mode=QUIZ_MODE_FILTERS[quiz_mode],
        sort=SORT_OPTIONS[sort],
        page=page,
        page_size=page_size,
    )
