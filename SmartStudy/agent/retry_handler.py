# ---------------------------------------------------------
# SmartStudy - Centralized Agent Retry Handler
# Phase 12: Advanced Agentic AI Workflows
# ---------------------------------------------------------

import logging
import math
import time

from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

from groq import RateLimitError


logger = logging.getLogger(__name__)


# Maximum retries across one agent workflow.
MAX_GROQ_RETRIES = 2

# Maximum cumulative retry waiting time in seconds.
MAX_RETRY_WAIT_SECONDS = 60.0

# Default delay when provider guidance is unavailable.
DEFAULT_RETRY_DELAY = 20.0


def get_retry_delay(exception):
    """
    Determine the retry delay using provider response
    headers when available.
    """

    headers = exception.response.headers

    # Check the provider's millisecond retry header.
    retry_after_ms = headers.get("retry-after-ms")

    if retry_after_ms is not None:

        try:
            delay = float(retry_after_ms) / 1000

            if math.isfinite(delay) and delay >= 0:
                return max(1.0, delay)

        except (ValueError, TypeError):
            pass

    # Check the standard Retry-After header.
    retry_after = headers.get("retry-after")

    if retry_after is not None:

        try:
            delay = float(retry_after)

            if math.isfinite(delay) and delay >= 0:
                return max(1.0, delay)

        except (ValueError, TypeError):
            pass

        # Retry-After may also contain an HTTP date.
        try:
            retry_time = parsedate_to_datetime(retry_after)

            if retry_time.tzinfo is None:
                retry_time = retry_time.replace(
                    tzinfo=timezone.utc
                )

            delay = (
                retry_time - datetime.now(timezone.utc)
            ).total_seconds()

            return max(1.0, delay)

        except (ValueError, TypeError, OverflowError):
            pass

    # Use a conservative default if no valid header exists.
    return DEFAULT_RETRY_DELAY


class GroqRetryHandler:
    """
    Manage bounded rate-limit retries across a single
    Groq agent workflow.
    """

    def __init__(self):

        self.retry_count = 0
        self.total_wait_seconds = 0.0

    def execute(self, operation, **kwargs):
        """
        Execute a Groq API operation and retry temporary
        rate-limit failures within the available budget.
        """

        while True:

            try:

                return operation(**kwargs)

            except RateLimitError as exception:

                # Stop when the retry allowance is exhausted.
                if self.retry_count >= MAX_GROQ_RETRIES:

                    logger.warning(
                        "Groq retry allowance exhausted."
                    )

                    raise

                delay = get_retry_delay(exception)

                remaining_wait = (
                    MAX_RETRY_WAIT_SECONDS
                    - self.total_wait_seconds
                )

                # Do not retry earlier than the provider
                # recommends or exceed the waiting budget.
                if delay > remaining_wait:

                    logger.warning(
                        "Groq retry waiting budget exhausted."
                    )

                    raise

                self.retry_count += 1
                self.total_wait_seconds += delay

                logger.warning(
                    "Groq rate limit reached. "
                    "Retry %d/%d in %.2f seconds.",
                    self.retry_count,
                    MAX_GROQ_RETRIES,
                    delay
                )

                time.sleep(delay)