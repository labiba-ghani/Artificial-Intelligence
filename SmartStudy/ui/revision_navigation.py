"""Safe navigation requests from the Learning Compass."""

from services.topic_normalization_service import normalize_topic


REVISION_REQUEST_KEY = "compass_revision_request"

SUPPORTED_DESTINATIONS = (
    "assistant",
    "quizzes",
)


def prepare_revision_request(state, topic, destination):
    """Prepare navigation without modifying existing learning state."""

    if destination not in SUPPORTED_DESTINATIONS:
        raise ValueError("Unsupported revision destination.")

    canonical_topic = normalize_topic(topic)

    if canonical_topic is None:
        raise ValueError("Invalid revision topic.")

    state[REVISION_REQUEST_KEY] = {
        "topic": canonical_topic,
        "destination": destination,
    }


def get_revision_request(state, destination):
    """Retrieve a request intended for the specified destination."""

    request = state.get(REVISION_REQUEST_KEY)

    if not isinstance(request, dict):
        return None

    if request.get("destination") != destination:
        return None

    return request.copy()


def consume_revision_request(state, destination):
    """Consume a matching request exactly once."""

    request = get_revision_request(state, destination)

    if request is not None:
        state.pop(REVISION_REQUEST_KEY, None)

    return request


def build_revision_prompt(topic):
    """Prepare an editable academic revision prompt."""

    canonical_topic = normalize_topic(topic)

    if canonical_topic is None:
        raise ValueError("Invalid revision topic.")

    return (
        f"Help me revise {canonical_topic}. "
        "Explain the key concepts, provide worked examples, "
        "and highlight common mistakes."
    )
