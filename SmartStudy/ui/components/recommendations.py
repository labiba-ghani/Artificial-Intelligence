"""Reusable presentation components for the Learning Compass."""

from html import escape

import streamlit as st

from services.topic_normalization_service import normalize_topic
from ui.components.artwork import artwork_html
from ui.revision_navigation import prepare_revision_request


PRIORITY_STYLES = {
    "High": "high",
    "Medium": "medium",
    "Low": "low",
    "Limited Data": "limited",
}

PRIORITY_ORDER = {
    "High": 0,
    "Medium": 1,
    "Low": 2,
    "Limited Data": 3,
}

PRIORITY_FILTERS = (
    "All topics",
    "High",
    "Medium",
    "Low",
    "Limited Data",
)

SORT_OPTIONS = (
    "Revision priority",
    "Lowest accuracy",
    "Highest accuracy",
    "Most practised",
    "Topic name",
)


def filter_recommendations(
    recommendations,
    search="",
    priority="All topics",
    sort_by="Revision priority",
):
    """Filter and sort recommendations without modifying input data."""

    search = search.strip().casefold()

    canonical_search = normalize_topic(search) or search

    results = []

    for item in recommendations:

        topic = item["topic"].casefold()

        if search and (
            search not in topic
            and canonical_search not in topic
        ):
            continue

        if (
            priority != "All topics"
            and item["priority"] != priority
        ):
            continue

        results.append(item)

    sort_keys = {
        "Revision priority": lambda item: (
            PRIORITY_ORDER[item["priority"]],
            item["accuracy"],
            -item["attempted"],
            item["topic"],
        ),
        "Lowest accuracy": lambda item: (
            item["accuracy"],
            item["topic"],
        ),
        "Highest accuracy": lambda item: (
            -item["accuracy"],
            item["topic"],
        ),
        "Most practised": lambda item: (
            -item["attempted"],
            item["topic"],
        ),
        "Topic name": lambda item: (
            item["topic"].casefold(),
        ),
    }

    return sorted(
        results,
        key=sort_keys.get(
            sort_by,
            sort_keys["Revision priority"],
        ),
    )


def render_compass_header():
    """Render the illustrated academic hero."""

    artwork = artwork_html(
        "mascot",
        "studying",
        width=155,
    )

    st.html(f"""
        <section class="ss-compass-hero">
            <div class="ss-compass-hero-copy">
                <div class="ss-compass-eyebrow">
                    YOUR PERSONAL REVISION GUIDE
                </div>
                <h1>Learning Compass</h1>
                <p>
                    Find your direction, build confidence
                    and grow at your own pace.
                </p>
                <div class="ss-compass-handwritten">
                    Every little step counts.
                </div>
            </div>
            <div class="ss-compass-artwork">
                {artwork}
            </div>
        </section>
    """)


def render_priority_summary(summary):
    """Display the number of topics in each priority category."""

    cards = (
        ("high", "Priority revision", "high",
         "Revisit core concepts"),
        ("medium", "Keep practising", "medium",
         "Build understanding"),
        ("low", "Maintain knowledge", "low",
         "Keep knowledge fresh"),
        ("limited_data", "More practice needed", "limited",
         "Gather more evidence"),
    )

    content = []

    for key, label, style, description in cards:

        count = int(summary[key])

        content.append(f"""
            <article class="
                ss-compass-summary-card
                ss-compass-{style}
            ">
                <div class="ss-compass-summary-label">
                    {label}
                </div>
                <div class="ss-compass-summary-value">
                    {count}
                </div>
                <div class="ss-compass-summary-description">
                    {description}
                </div>
            </article>
        """)

    st.html(
        '<div class="ss-compass-summary-grid">'
        + "".join(content)
        + "</div>"
    )


def render_recommendation_card(item):
    """Render one evidence-aware recommendation."""

    topic = escape(item["topic"].title())
    priority = escape(item["priority"])

    style = PRIORITY_STYLES[item["priority"]]

    accuracy = float(item["accuracy"])
    progress = min(max(accuracy, 0.0), 100.0)

    attempted = int(item["attempted"])
    correct = int(item["correct"])
    incorrect = int(item["incorrect"])

    reason = escape(item["reason"])
    message = escape(item["recommendation"])

    priority_label = (
        "Limited data"
        if item["priority"] == "Limited Data"
        else f"{priority} priority"
    )

    answer_label = (
        "answered question"
        if attempted == 1
        else "answered questions"
    )

    st.html(f"""
        <article class="
            ss-compass-card
            ss-compass-{style}
        ">
            <div class="ss-compass-card-heading">
                <h3>{topic}</h3>
                <span class="ss-compass-priority">
                    {priority_label}
                </span>
            </div>

            <div class="ss-compass-accuracy">
                {accuracy:.2f}%
                <span>Observed accuracy</span>
            </div>

            <div
                class="ss-compass-progress"
                role="progressbar"
                aria-label="Observed quiz accuracy"
                aria-valuemin="0"
                aria-valuemax="100"
                aria-valuenow="{progress:.2f}"
            >
                <div style="width: {progress:.2f}%"></div>
            </div>

            <div class="ss-compass-evidence">
                Based on {attempted} {answer_label}
            </div>

            <div class="ss-compass-answer-stats">
                <span>{correct} correct</span>
                <span>{incorrect} incorrect</span>
            </div>

            <div class="ss-compass-reason">
                <strong>Why this recommendation?</strong>
                <p>{reason}</p>
            </div>

            <p class="ss-compass-message">
                {message}
            </p>
        </article>
    """)

    with st.expander("Suggested learning activities"):

        for activity in item["activities"]:
            st.text("- " + activity)


def render_revision_actions(item):
    """Navigate without automatically generating learning content."""

    topic = item["topic"]

    with st.container(key=f"ss_revision_actions_{topic}"):

        left, right = st.columns(2)

        with left:
            if st.button(
                "Revise with AI",
                key=f"compass_assistant_{topic}",
                icon=":material/chat:",
                type="primary",
                width="stretch",
            ):
                prepare_revision_request(
                    st.session_state,
                    topic,
                    "assistant",
                )
                st.switch_page("ui/pages/assistant.py")

        with right:
            if st.button(
                "Practise topic",
                key=f"compass_quiz_{topic}",
                icon=":material/quiz:",
                width="stretch",
            ):
                prepare_revision_request(
                    st.session_state,
                    topic,
                    "quizzes",
                )
                st.switch_page("ui/pages/quizzes.py")


def render_empty_state(filtered=False):
    """Display a helpful empty or filtered state."""

    artwork = artwork_html(
        "mascot",
        "waiting",
        width=125,
    )

    if filtered:
        title = "No matching topics"
        description = (
            "Try another search or change your priority filter."
        )
    else:
        title = "Your learning journey starts here"
        description = (
            "Complete some quizzes to receive personalized "
            "revision guidance based on your learning history."
        )

    st.html(f"""
        <section class="ss-compass-empty">
            {artwork}
            <h3>{title}</h3>
            <p>{description}</p>
        </section>
    """)


def render_encouragement():
    """Render a supportive closing note from Scribble."""

    artwork = artwork_html(
        "mascot",
        "celebrating",
        width=80,
    )

    st.html(f"""
        <section class="ss-compass-note">
            {artwork}
            <div>
                <div class="ss-compass-handwritten">
                    A little note from Scribble
                </div>
                <p>
                    Progress, not perfection. Every question
                    you practise is another step forward.
                </p>
            </div>
        </section>
    """)
