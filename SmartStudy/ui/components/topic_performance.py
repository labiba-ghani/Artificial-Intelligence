"""Presentation components for mode-specific topic performance."""

import streamlit as st


SORT_OPTIONS = (
    "Lowest accuracy",
    "Highest accuracy",
    "Most attempted",
    "Topic name",
)


def filter_topics(topics, query="", sort_by="Lowest accuracy"):
    """Filter and sort topic records without modifying the source."""

    normalized_query = query.strip().casefold()

    selected = [
        topic for topic in topics
        if normalized_query in topic["topic"].casefold()
    ]

    sort_keys = {
        "Lowest accuracy": lambda item: (
            item["accuracy"],
            -item["attempted"],
            item["topic"],
        ),
        "Highest accuracy": lambda item: (
            -item["accuracy"],
            -item["attempted"],
            item["topic"],
        ),
        "Most attempted": lambda item: (
            -item["attempted"],
            item["topic"],
        ),
        "Topic name": lambda item: item["topic"].casefold(),
    }

    if sort_by not in sort_keys:
        raise ValueError("Unsupported topic sorting option.")

    return sorted(selected, key=sort_keys[sort_by])


def get_topic_highlights(topics):
    """Identify observed strengths and revision priorities."""

    eligible = [
        topic for topic in topics
        if topic["attempted"] > 0
    ]

    if not eligible:
        return None, None

    strongest = min(
        eligible,
        key=lambda item: (
            -item["accuracy"],
            -item["attempted"],
            item["topic"],
        ),
    )

    weakest = min(
        eligible,
        key=lambda item: (
            item["accuracy"],
            -item["attempted"],
            item["topic"],
        ),
    )

    if (
        len(eligible) == 1
        or strongest["accuracy"] == weakest["accuracy"]
    ):
        weakest = None

    return strongest, weakest


def render_topic_highlight(title, topic, empty_message):
    """Display an individual topic highlight."""

    st.markdown(f"**{title}**")

    if topic is None:
        st.caption(empty_message)
        return

    st.text(topic["topic"])

    st.metric(
        "Observed Accuracy",
        f"{topic['accuracy']:.2f}%",
    )

    st.caption(
        f"{topic['correct']} of "
        f"{topic['attempted']} answers correct"
    )

    if topic["attempted"] < 3:
        st.caption("Limited practice data")


def render_topic_performance(topics, mode):
    """Render topic analytics for the selected practice mode."""

    with st.container(
        key="ss_analytics_topics",
        border=True,
    ):
        st.subheader("Your Learning Chapters")

        st.caption(
            "Discover your strengths and what "
            "could benefit from more practice."
        )

        if not topics:
            st.info(
                "Complete quiz questions to begin "
                "tracking your topic performance."
            )
            return

        strongest, weakest = get_topic_highlights(topics)

        left, right = st.columns(2)

        with left:
            with st.container(
                key="ss_topic_strength",
                border=True,
            ):
                render_topic_highlight(
                    "Strongest Recorded Topic",
                    strongest,
                    "No topic performance recorded yet.",
                )

        with right:
            with st.container(
                key="ss_topic_revision",
                border=True,
            ):
                render_topic_highlight(
                    "Revision Focus",
                    weakest,
                    "More varied practice will help "
                    "identify your revision priorities.",
                )

        st.caption(
            "Topic comparisons reflect recorded answers, "
            "not a definitive assessment of mastery."
        )

        st.markdown("#### Topic Breakdown")

        search_column, sort_column = st.columns([2, 1])

        with search_column:
            query = st.text_input(
                "Search topics",
                placeholder="Find a learning topic...",
                key=f"analytics_topic_search_{mode}",
            )

        with sort_column:
            sort_by = st.selectbox(
                "Sort topics",
                SORT_OPTIONS,
                key=f"analytics_topic_sort_{mode}",
            )

        selected = filter_topics(
            topics,
            query,
            sort_by,
        )

        st.caption(
            f"Showing {len(selected)} of {len(topics)} topics"
        )

        if not selected:
            st.info("No topics match your search.")
            return

        for topic in selected:
            with st.container(border=True):
                name_column, accuracy_column = st.columns(
                    [3, 1]
                )

                name_column.text(topic["topic"])

                accuracy_column.write(
                    f"{topic['accuracy']:.2f}%"
                )

                st.progress(
                    topic["accuracy"] / 100
                )

                st.caption(
                    f"{topic['attempted']} questions attempted"
                    f" | {topic['correct']} correct"
                    f" | {topic['incorrect']} incorrect"
                )
