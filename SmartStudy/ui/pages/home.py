"""SmartStudy illustrated home dashboard."""

from html import escape

import streamlit as st

from services import (
    analytics_service,
    memory_service,
    recommendation_service,
)

from ui.components.artwork import artwork_html
from ui.components.cards import render_stat_card
from ui.components.welcome import render_welcome_banner
from ui.theme import load_stylesheet


QUICK_ACTIONS = (
    {
        "key": "assistant",
        "title": "Ask Scribble",
        "description": "Explore your curiosity with AI.",
        "category": "mascot",
        "artwork": "thinking",
        "page": "ui/pages/assistant.py",
        "accent": "blue",
        "label": "Ask a question",
    },
    {
        "key": "documents",
        "title": "Your bookshelf",
        "description": "Bring your study notes to life.",
        "category": "illustrations",
        "artwork": "books",
        "page": "ui/pages/documents.py",
        "accent": "neutral",
        "label": "Explore documents",
    },
    {
        "key": "quizzes",
        "title": "Practise a quiz",
        "description": "Discover how much you know.",
        "category": "illustrations",
        "artwork": "stationery",
        "page": "ui/pages/quizzes.py",
        "accent": "blush",
        "label": "Start practising",
    },
    {
        "key": "planner",
        "title": "Plan your studies",
        "description": "Make a little time to grow.",
        "category": "illustrations",
        "artwork": "planner",
        "page": "ui/pages/planner.py",
        "accent": "green",
        "label": "Create a plan",
    },
)


def render_section_heading(
    title: str,
    note: str = "",
) -> None:
    """Render an academic section heading."""

    st.html(
        f"""
        <div class="ss-home-section-heading">
            <h2>{escape(title)}</h2>
            <p>{escape(note)}</p>
        </div>
        """
    )


def render_overview() -> None:
    """Display real learning statistics."""

    render_section_heading(
        "Your learning journey",
        "Little achievements add up.",
    )

    try:
        activity = (
            analytics_service.get_learning_activity_summary()
        )

        performance = (
            analytics_service.get_quiz_performance_summary()
        )

        columns = st.columns(3)

        with columns[0]:
            render_stat_card(
                label="Learning Activities",
                value=activity["total_interactions"],
                icon="✎",
                description="Every discovery matters",
                accent="blue",
            )

        with columns[1]:
            render_stat_card(
                label="Completed Quizzes",
                value=performance["total_quizzes"],
                icon="✓",
                description="Knowledge put into practice",
                accent="blush",
            )

        with columns[2]:
            render_stat_card(
                label="Quiz Accuracy",
                value=f"{performance['accuracy']:.2f}%",
                icon="☆",
                description="Keep growing",
                accent="green",
            )

    except Exception:
        st.warning(
            "Your learning overview is temporarily unavailable."
        )


def render_quick_actions() -> None:
    """Display compact illustrated navigation cards."""

    render_section_heading(
        "What shall we learn today?",
        "Choose your next little adventure.",
    )

    with st.container(key="ss_quick_actions"):

        columns = st.columns(4, gap="small")

        for column, action in zip(columns, QUICK_ACTIONS):

            with column:

                with st.container(
                    key="ss_home_action_" + action["accent"],
                    border=False,
                ):

                    st.html(
                        '<div class="ss-home-action-art">'
                        + artwork_html(
                            action["category"],
                            action["artwork"],
                            width=150,
                        )
                        + "</div>"
                    )

                    st.html(
                        f"""
                        <div class="ss-home-action-copy">
                            <h3>
                                {escape(action["title"])}
                            </h3>
                            <p>
                                {escape(action["description"])}
                            </p>
                        </div>
                        """
                    )

                    st.page_link(
                        action["page"],
                        label=action["label"],
                        icon=":material/arrow_forward:",
                    )


def render_home_empty_state(
    title: str,
    description: str,
    illustration: str,
) -> None:
    """Display an illustrated empty state."""

    st.html(
        '<div class="ss-home-empty">'
        + artwork_html(
            "illustrations",
            illustration,
            width=140,
        )
        + f"""
            <h3>{escape(title)}</h3>
            <p>{escape(description)}</p>
        </div>
        """
    )


def render_recent_activity() -> None:
    """Display the latest learning interactions."""

    render_section_heading(
        "Recent learning activity",
        "Pages from your learning journal.",
    )

    try:

        history = (
            memory_service.retrieve_learning_history(
                limit=5
            )
        )

        if not history:

            render_home_empty_state(
                "A fresh page awaits",
                "Ask your first question or complete a quiz.",
                "journal",
            )

            return

        labels = {
            "general_question": ("AI Question", "✧"),
            "document_question": ("Document Question", "▤"),
            "quiz": ("Quiz", "✓"),
        }

        for record in history:

            label, icon = labels.get(
                record["interaction_type"],
                ("Learning Activity", "✎"),
            )

            topic = escape(str(record["topic"]))

            timestamp = escape(
                str(record["created_at"])
            )

            st.html(
                f"""
                <article class="ss-home-activity">

                    <div class="ss-activity-icon"
                         aria-hidden="true">
                        {icon}
                    </div>

                    <div class="ss-activity-copy">

                        <div class="ss-activity-label">
                            {label}
                        </div>

                        <div class="ss-activity-topic">
                            {topic}
                        </div>

                        <div class="ss-activity-date">
                            {timestamp}
                        </div>

                    </div>

                </article>
                """
            )

        st.page_link(
            "ui/pages/history.py",
            label="View learning journal",
            icon=":material/arrow_forward:",
        )

    except Exception:

        st.warning(
            "Unable to retrieve recent learning activity."
        )


def render_revision_priorities() -> None:
    """Display personalized revision priorities."""

    render_section_heading(
        "Your revision priorities",
        "Give these topics a little attention.",
    )

    try:

        recommendations = (
            recommendation_service.get_display_recommendations()
        )

        if not recommendations:

            render_home_empty_state(
                "Room to grow",
                "Complete some quizzes to discover "
                "your personalized revision priorities.",
                "books",
            )

            return

        for recommendation in recommendations[:3]:

            priority = str(
                recommendation["priority"]
            ).lower()

            if priority not in {"high", "medium", "low"}:
                priority = "unknown"

            accuracy = min(
                max(
                    float(recommendation["accuracy"]),
                    0.0,
                ),
                100.0,
            )

            topic = escape(
                str(recommendation["topic"]).title()
            )

            description = escape(
                str(recommendation["recommendation"])
            )

            st.html(
                f"""
                <article class="ss-revision-card
                                ss-priority-{priority}">

                    <div class="ss-revision-top">

                        <h3>{topic}</h3>

                        <span class="ss-priority-label">
                            {priority.title()} priority
                        </span>

                    </div>

                    <div class="ss-revision-accuracy">
                        Accuracy: {accuracy:.1f}%
                    </div>

                    <progress
                        class="ss-revision-progress"
                        value="{accuracy}"
                        max="100"
                        aria-label="Quiz accuracy">
                        {accuracy:.1f}%
                    </progress>

                    <p>{description}</p>

                </article>
                """
            )

        st.page_link(
            "ui/pages/recommendations.py",
            label="Explore recommendations",
            icon=":material/arrow_forward:",
        )

    except Exception:

        st.warning(
            "Unable to retrieve revision priorities."
        )


def render_footer() -> None:
    """Display a friendly academic closing message."""

    st.html(
        '<footer class="ss-home-footer">'
        + artwork_html(
            "illustrations",
            "coffee_books",
            width=150,
        )
        + """
            <div>
                <h3>Every little step counts.</h3>
                <p>
                    Make time for learning,
                    and remember to rest too.
                </p>
            </div>
        </footer>
        """
    )


def render() -> None:
    """Render the complete SmartStudy Home dashboard."""

    load_stylesheet("home.css")

    with st.container(key="ss_home_dashboard"):

        render_welcome_banner()

        render_overview()

        render_quick_actions()

        left, right = st.columns(2)

        with left:
            render_recent_activity()

        with right:
            render_revision_priorities()

        render_footer()


if __name__ == "__main__":
    render()