# ---------------------------------------------------------
# SmartStudy - Automated Retry Handler Tests
# Phase 12: Advanced Agentic AI Workflows
# ---------------------------------------------------------

import unittest
import httpx

from datetime import datetime, timezone
from unittest.mock import Mock, patch
from groq import RateLimitError

from agent.retry_handler import (
    GroqRetryHandler,
    get_retry_delay,
    MAX_GROQ_RETRIES,
    MAX_RETRY_WAIT_SECONDS,
    DEFAULT_RETRY_DELAY
)


class TestRetryHandler(unittest.TestCase):
    """
    Verify rate-limit recovery, retry delays and
    workflow-level execution safeguards.
    """

    def create_rate_limit_error(self, headers=None):
        """
        Create a simulated Groq HTTP 429 exception.
        No actual network request is performed.
        """

        request = httpx.Request(
            "POST",
            "https://example.com"
        )

        response = httpx.Response(
            429,
            headers=headers or {},
            request=request
        )

        return RateLimitError(
            "Simulated rate limit",
            response=response,
            body=None
        )

    # -----------------------------------------------------
    # Retry Delay Tests
    # -----------------------------------------------------

    def test_retry_after_seconds(self):

        error = self.create_rate_limit_error(
            {"retry-after": "16"}
        )

        self.assertEqual(get_retry_delay(error), 16.0)

    def test_retry_after_milliseconds(self):

        error = self.create_rate_limit_error(
            {"retry-after-ms": "5000"}
        )

        self.assertEqual(get_retry_delay(error), 5.0)

    def test_millisecond_header_priority(self):

        error = self.create_rate_limit_error({
            "retry-after-ms": "3000",
            "retry-after": "20"
        })

        self.assertEqual(get_retry_delay(error), 3.0)

    def test_missing_retry_headers(self):

        error = self.create_rate_limit_error()

        self.assertEqual(
            get_retry_delay(error),
            DEFAULT_RETRY_DELAY
        )

    def test_invalid_retry_header(self):

        error = self.create_rate_limit_error(
            {"retry-after": "invalid"}
        )

        self.assertEqual(
            get_retry_delay(error),
            DEFAULT_RETRY_DELAY
        )

    def test_negative_retry_delay(self):

        error = self.create_rate_limit_error(
            {"retry-after": "-10"}
        )

        self.assertEqual(
            get_retry_delay(error),
            DEFAULT_RETRY_DELAY
        )

    def test_minimum_retry_delay(self):

        error = self.create_rate_limit_error(
            {"retry-after": "0"}
        )

        self.assertEqual(get_retry_delay(error), 1.0)

    # -----------------------------------------------------
    # Additional Retry Header Edge-Case Tests
    # -----------------------------------------------------

    def test_invalid_millisecond_header_fallback(self):

        error = self.create_rate_limit_error({
            "retry-after-ms": "invalid",
            "retry-after": "15"
        })

        self.assertEqual(
            get_retry_delay(error),
            15.0
        )

    def test_negative_millisecond_header_fallback(self):

        error = self.create_rate_limit_error({
            "retry-after-ms": "-5000",
            "retry-after": "10"
        })

        self.assertEqual(
            get_retry_delay(error),
            10.0
        )

    def test_non_finite_millisecond_headers(self):

        for value in ("nan", "inf", "-inf"):

            with self.subTest(value=value):

                error = self.create_rate_limit_error({
                    "retry-after-ms": value,
                    "retry-after": "12"
                })

                self.assertEqual(
                    get_retry_delay(error),
                    12.0
                )

    def test_non_finite_second_headers(self):

        for value in ("nan", "inf", "-inf"):

            with self.subTest(value=value):

                error = self.create_rate_limit_error({
                    "retry-after": value
                })

                self.assertEqual(
                    get_retry_delay(error),
                    DEFAULT_RETRY_DELAY
                )

    def test_invalid_millisecond_header_without_fallback(self):

        error = self.create_rate_limit_error({
            "retry-after-ms": "invalid"
        })

        self.assertEqual(
            get_retry_delay(error),
            DEFAULT_RETRY_DELAY
        )

    @patch("agent.retry_handler.datetime")
    def test_http_date_retry_header(self, mock_datetime):

        mock_datetime.now.return_value = datetime(
            2026, 11, 29, 12, 0, 0,
            tzinfo=timezone.utc
        )

        error = self.create_rate_limit_error({
            "retry-after":
                "Sun, 29 Nov 2026 12:00:30 GMT"
        })

        self.assertEqual(
            get_retry_delay(error),
            30.0
        )

    @patch("agent.retry_handler.datetime")
    def test_http_date_without_timezone(self, mock_datetime):

        mock_datetime.now.return_value = datetime(
            2026, 11, 29, 12, 0, 0,
            tzinfo=timezone.utc
        )

        error = self.create_rate_limit_error({
            "retry-after":
                "Sun, 29 Nov 2026 12:00:25"
        })

        self.assertEqual(
            get_retry_delay(error),
            25.0
        )

    @patch("agent.retry_handler.datetime")
    def test_expired_http_date_retry_header(self, mock_datetime):

        mock_datetime.now.return_value = datetime(
            2026, 11, 29, 12, 0, 0,
            tzinfo=timezone.utc
        )

        error = self.create_rate_limit_error({
            "retry-after":
                "Sun, 29 Nov 2026 11:59:30 GMT"
        })

        self.assertEqual(
            get_retry_delay(error),
            1.0
        )

    # -----------------------------------------------------
    # Operation Execution Tests
    # -----------------------------------------------------

    @patch("agent.retry_handler.time.sleep")
    def test_successful_operation(self, mock_sleep):

        handler = GroqRetryHandler()

        operation = Mock(return_value="Success")

        result = handler.execute(operation)

        self.assertEqual(result, "Success")
        self.assertEqual(handler.retry_count, 0)
        self.assertEqual(handler.total_wait_seconds, 0.0)

        operation.assert_called_once()
        mock_sleep.assert_not_called()

    @patch("agent.retry_handler.time.sleep")
    def test_success_after_one_retry(self, mock_sleep):

        handler = GroqRetryHandler()

        error = self.create_rate_limit_error(
            {"retry-after": "5"}
        )

        operation = Mock(
            side_effect=[error, "Recovered"]
        )

        result = handler.execute(operation)

        self.assertEqual(result, "Recovered")
        self.assertEqual(handler.retry_count, 1)
        self.assertEqual(handler.total_wait_seconds, 5.0)
        self.assertEqual(operation.call_count, 2)

        mock_sleep.assert_called_once_with(5.0)

    @patch("agent.retry_handler.time.sleep")
    def test_success_after_two_retries(self, mock_sleep):

        handler = GroqRetryHandler()

        error = self.create_rate_limit_error(
            {"retry-after": "10"}
        )

        operation = Mock(
            side_effect=[error, error, "Recovered"]
        )

        result = handler.execute(operation)

        self.assertEqual(result, "Recovered")
        self.assertEqual(handler.retry_count, 2)
        self.assertEqual(handler.total_wait_seconds, 20.0)
        self.assertEqual(operation.call_count, 3)
        self.assertEqual(mock_sleep.call_count, 2)

    @patch("agent.retry_handler.time.sleep")
    def test_retry_limit_exhausted(self, mock_sleep):

        handler = GroqRetryHandler()

        error = self.create_rate_limit_error(
            {"retry-after": "5"}
        )

        operation = Mock(side_effect=error)

        with self.assertRaises(RateLimitError):

            handler.execute(operation)

        self.assertEqual(
            handler.retry_count,
            MAX_GROQ_RETRIES
        )

        self.assertEqual(
            operation.call_count,
            MAX_GROQ_RETRIES + 1
        )

        self.assertEqual(
            mock_sleep.call_count,
            MAX_GROQ_RETRIES
        )

    @patch("agent.retry_handler.time.sleep")
    def test_waiting_budget_exceeded(self, mock_sleep):

        handler = GroqRetryHandler()

        error = self.create_rate_limit_error(
            {"retry-after": "120"}
        )

        operation = Mock(side_effect=error)

        with self.assertRaises(RateLimitError):

            handler.execute(operation)

        self.assertEqual(handler.retry_count, 0)
        self.assertEqual(handler.total_wait_seconds, 0.0)

        operation.assert_called_once()
        mock_sleep.assert_not_called()

    @patch("agent.retry_handler.time.sleep")
    def test_cumulative_waiting_budget(self, mock_sleep):

        handler = GroqRetryHandler()

        first_error = self.create_rate_limit_error(
            {"retry-after": "40"}
        )

        second_error = self.create_rate_limit_error(
            {"retry-after": "30"}
        )

        operation = Mock(
            side_effect=[first_error, second_error]
        )

        with self.assertRaises(RateLimitError):

            handler.execute(operation)

        self.assertEqual(handler.retry_count, 1)
        self.assertEqual(handler.total_wait_seconds, 40.0)

        self.assertLessEqual(
            handler.total_wait_seconds,
            MAX_RETRY_WAIT_SECONDS
        )

        mock_sleep.assert_called_once_with(40.0)

    @patch("agent.retry_handler.time.sleep")
    def test_non_rate_limit_error(self, mock_sleep):

        handler = GroqRetryHandler()

        operation = Mock(
            side_effect=ConnectionError(
                "Simulated connection failure"
            )
        )

        with self.assertRaises(ConnectionError):

            handler.execute(operation)

        self.assertEqual(handler.retry_count, 0)

        operation.assert_called_once()
        mock_sleep.assert_not_called()

    # -----------------------------------------------------
    # Workflow-Level Retry Tests
    # -----------------------------------------------------

    @patch("agent.retry_handler.time.sleep")
    def test_shared_workflow_retry_budget(self, mock_sleep):

        handler = GroqRetryHandler()

        error = self.create_rate_limit_error(
            {"retry-after": "5"}
        )

        first_operation = Mock(
            side_effect=[error, "First result"]
        )

        second_operation = Mock(
            side_effect=[error, "Second result"]
        )

        third_operation = Mock(side_effect=error)

        self.assertEqual(
            handler.execute(first_operation),
            "First result"
        )

        self.assertEqual(
            handler.execute(second_operation),
            "Second result"
        )

        with self.assertRaises(RateLimitError):

            handler.execute(third_operation)

        self.assertEqual(handler.retry_count, 2)
        self.assertEqual(handler.total_wait_seconds, 10.0)
        self.assertEqual(mock_sleep.call_count, 2)

        third_operation.assert_called_once()

    @patch("agent.retry_handler.time.sleep")
    def test_independent_workflow_budgets(self, mock_sleep):

        first_handler = GroqRetryHandler()
        second_handler = GroqRetryHandler()

        error = self.create_rate_limit_error(
            {"retry-after": "5"}
        )

        operation = Mock(
            side_effect=[error, "Recovered"]
        )

        first_handler.execute(operation)

        self.assertEqual(first_handler.retry_count, 1)
        self.assertEqual(second_handler.retry_count, 0)
        self.assertEqual(
            second_handler.total_wait_seconds,
            0.0
        )

    @patch("agent.retry_handler.time.sleep")
    def test_original_arguments_preserved(self, mock_sleep):

        handler = GroqRetryHandler()

        error = self.create_rate_limit_error(
            {"retry-after": "5"}
        )

        operation = Mock(
            side_effect=[error, "Recovered"]
        )

        messages = [
            {
                "role": "user",
                "content": "Analyze my learning progress."
            }
        ]

        result = handler.execute(
            operation,
            model="openai/gpt-oss-20b",
            messages=messages
        )

        self.assertEqual(result, "Recovered")
        self.assertEqual(operation.call_count, 2)

        for recorded_call in operation.call_args_list:

            self.assertEqual(
                recorded_call.kwargs["model"],
                "openai/gpt-oss-20b"
            )

            self.assertIs(
                recorded_call.kwargs["messages"],
                messages
            )

    # -----------------------------------------------------
    # Retry Waiting-Budget Boundary Tests
    # -----------------------------------------------------

    @patch("agent.retry_handler.time.sleep")
    def test_delay_below_waiting_budget(self, mock_sleep):

        handler = GroqRetryHandler()

        error = self.create_rate_limit_error({
            "retry-after": "59"
        })

        operation = Mock(
            side_effect=[error, "Recovered"]
        )

        result = handler.execute(operation)

        self.assertEqual(result, "Recovered")
        self.assertEqual(handler.retry_count, 1)
        self.assertEqual(handler.total_wait_seconds, 59.0)
        self.assertEqual(operation.call_count, 2)

        mock_sleep.assert_called_once_with(59.0)

    @patch("agent.retry_handler.time.sleep")
    def test_exact_waiting_budget(self, mock_sleep):

        handler = GroqRetryHandler()

        error = self.create_rate_limit_error({
            "retry-after": "60"
        })

        operation = Mock(
            side_effect=[error, "Recovered"]
        )

        result = handler.execute(operation)

        self.assertEqual(result, "Recovered")
        self.assertEqual(handler.retry_count, 1)

        self.assertEqual(
            handler.total_wait_seconds,
            MAX_RETRY_WAIT_SECONDS
        )

        self.assertEqual(operation.call_count, 2)

        mock_sleep.assert_called_once_with(60.0)

    @patch("agent.retry_handler.time.sleep")
    def test_delay_just_above_waiting_budget(self, mock_sleep):

        handler = GroqRetryHandler()

        error = self.create_rate_limit_error({
            "retry-after-ms": "60001"
        })

        operation = Mock(side_effect=error)

        with self.assertRaises(RateLimitError):

            handler.execute(operation)

        self.assertEqual(handler.retry_count, 0)
        self.assertEqual(handler.total_wait_seconds, 0.0)

        operation.assert_called_once()
        mock_sleep.assert_not_called()

    @patch("agent.retry_handler.time.sleep")
    def test_exact_cumulative_waiting_budget(self, mock_sleep):

        handler = GroqRetryHandler()

        first_error = self.create_rate_limit_error({
            "retry-after": "35"
        })

        second_error = self.create_rate_limit_error({
            "retry-after": "25"
        })

        operation = Mock(
            side_effect=[
                first_error,
                second_error,
                "Recovered"
            ]
        )

        result = handler.execute(operation)

        self.assertEqual(result, "Recovered")

        self.assertEqual(
            handler.retry_count,
            MAX_GROQ_RETRIES
        )

        self.assertEqual(
            handler.total_wait_seconds,
            MAX_RETRY_WAIT_SECONDS
        )

        self.assertEqual(operation.call_count, 3)

        self.assertEqual(
            mock_sleep.call_count,
            2
        )

        self.assertEqual(
            [
                recorded_call.args[0]
                for recorded_call in mock_sleep.call_args_list
            ],
            [35.0, 25.0]
        )

    @patch("agent.retry_handler.time.sleep")
    def test_no_waiting_budget_remaining(self, mock_sleep):

        handler = GroqRetryHandler()

        first_error = self.create_rate_limit_error({
            "retry-after": "60"
        })

        second_error = self.create_rate_limit_error({
            "retry-after": "1"
        })

        operation = Mock(
            side_effect=[
                first_error,
                second_error
            ]
        )

        with self.assertRaises(RateLimitError):

            handler.execute(operation)

        self.assertEqual(handler.retry_count, 1)

        self.assertEqual(
            handler.total_wait_seconds,
            MAX_RETRY_WAIT_SECONDS
        )

        self.assertEqual(operation.call_count, 2)

        mock_sleep.assert_called_once_with(60.0)

if __name__ == "__main__":
    unittest.main()