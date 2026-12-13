# ---------------------------------------------------------
# SmartStudy - Automated Groq Agent Workflow Tests
# Phase 12: Advanced Agentic AI Workflows
# ---------------------------------------------------------

import json
import unittest

from unittest.mock import patch, MagicMock

from agent.smartstudy_agent import (
    run_agent,
    run_groq_agent,
    MAX_TOOL_ROUNDS,
    GROQ_TIMEOUT
)

from agent.execution_guard import MAX_TOOL_CALLS
from agent.system_prompt import FINAL_RESPONSE_INSTRUCTION


class TestGroqAgent(unittest.TestCase):
    """
    Verify Groq agent workflows using simulated API responses.
    """

    def setUp(self):

        self.messages = [
            {
                "role": "user",
                "content": "Help me improve my learning."
            }
        ]

        self.mock_tool_result = {
            "total_quizzes": 6,
            "correct_answers": 3,
            "incorrect_answers": 3,
            "accuracy": 50.0
        }

    # -----------------------------------------------------
    # Mock Response Helpers
    # -----------------------------------------------------

    def create_tool_call(
        self,
        name,
        arguments=None,
        call_id="call_1"
    ):

        tool_call = MagicMock()

        tool_call.id = call_id
        tool_call.function.name = name

        tool_call.function.arguments = json.dumps(
            arguments if arguments is not None else {}
        )

        return tool_call

    def create_response(self, content=None, tool_calls=None):

        response = MagicMock()

        message = response.choices[0].message

        message.content = content
        message.tool_calls = tool_calls or []

        message.model_dump.return_value = {
            "role": "assistant",
            "content": content,
            "tool_calls": [
                {
                    "id": call.id,
                    "type": "function",
                    "function": {
                        "name": call.function.name,
                        "arguments": call.function.arguments
                    }
                }
                for call in message.tool_calls
            ]
        }

        return response

    # -----------------------------------------------------
    # Direct Response Tests
    # -----------------------------------------------------

    @patch("agent.smartstudy_agent.os.getenv")
    @patch("agent.smartstudy_agent.Groq")
    def test_direct_response(self, mock_groq, mock_getenv):

        mock_getenv.return_value = "test-api-key"

        client = mock_groq.return_value

        client.chat.completions.create.return_value = (
            self.create_response(
                content="BFS is a graph traversal algorithm."
            )
        )

        result = run_groq_agent(self.messages)

        self.assertEqual(
            result,
            "BFS is a graph traversal algorithm."
        )

        client.chat.completions.create.assert_called_once()

    @patch("agent.smartstudy_agent.os.getenv")
    @patch("agent.smartstudy_agent.Groq")
    def test_client_configuration(
        self,
        mock_groq,
        mock_getenv
    ):

        mock_getenv.return_value = "test-api-key"

        client = mock_groq.return_value

        client.chat.completions.create.return_value = (
            self.create_response(content="Test response")
        )

        run_groq_agent(self.messages)

        mock_groq.assert_called_once_with(
            api_key="test-api-key",
            timeout=GROQ_TIMEOUT,
            max_retries=0
        )

    # -----------------------------------------------------
    # Single Tool Execution Tests
    # -----------------------------------------------------

    @patch("agent.execution_guard.execute_agent_tool")
    @patch("agent.smartstudy_agent.os.getenv")
    @patch("agent.smartstudy_agent.Groq")
    def test_single_tool_execution(
        self,
        mock_groq,
        mock_getenv,
        mock_execute
    ):

        mock_getenv.return_value = "test-api-key"

        mock_execute.return_value = self.mock_tool_result

        client = mock_groq.return_value

        tool_call = self.create_tool_call(
            "get_quiz_performance_summary"
        )

        client.chat.completions.create.side_effect = [
            self.create_response(tool_calls=[tool_call]),
            self.create_response(
                content="Your overall quiz accuracy is 50%."
            )
        ]

        result = run_groq_agent(self.messages)

        self.assertEqual(
            result,
            "Your overall quiz accuracy is 50%."
        )

        mock_execute.assert_called_once_with(
            "get_quiz_performance_summary",
            {}
        )

        self.assertEqual(
            client.chat.completions.create.call_count,
            2
        )

    # -----------------------------------------------------
    # Multi-Step Workflow Tests
    # -----------------------------------------------------

    @patch("agent.execution_guard.execute_agent_tool")
    @patch("agent.smartstudy_agent.os.getenv")
    @patch("agent.smartstudy_agent.Groq")
    def test_multi_step_workflow(
        self,
        mock_groq,
        mock_getenv,
        mock_execute
    ):

        mock_getenv.return_value = "test-api-key"

        mock_execute.side_effect = [
            self.mock_tool_result,
            [{"topic": "Primary Keys", "minutes": 60}]
        ]

        client = mock_groq.return_value

        first_tool = self.create_tool_call(
            "get_quiz_performance_summary",
            call_id="call_1"
        )

        second_tool = self.create_tool_call(
            "get_personalized_study_plan",
            {"total_minutes": 60},
            call_id="call_2"
        )

        client.chat.completions.create.side_effect = [
            self.create_response(tool_calls=[first_tool]),
            self.create_response(tool_calls=[second_tool]),
            self.create_response(
                content="Study Primary Keys for 60 minutes."
            )
        ]

        result = run_groq_agent(self.messages)

        self.assertEqual(
            result,
            "Study Primary Keys for 60 minutes."
        )

        self.assertEqual(mock_execute.call_count, 2)

        self.assertEqual(
            client.chat.completions.create.call_count,
            3
        )

        mock_execute.assert_any_call(
            "get_quiz_performance_summary",
            {}
        )

        mock_execute.assert_any_call(
            "get_personalized_study_plan",
            {"total_minutes": 60}
        )

    # -----------------------------------------------------
    # Multiple Tools in One Round
    # -----------------------------------------------------

    @patch("agent.execution_guard.execute_agent_tool")
    @patch("agent.smartstudy_agent.os.getenv")
    @patch("agent.smartstudy_agent.Groq")
    def test_multiple_tools_in_one_round(
        self,
        mock_groq,
        mock_getenv,
        mock_execute
    ):

        mock_getenv.return_value = "test-api-key"

        mock_execute.side_effect = [
            self.mock_tool_result,
            {"total_interactions": 11}
        ]

        client = mock_groq.return_value

        first_tool = self.create_tool_call(
            "get_quiz_performance_summary",
            call_id="call_1"
        )

        second_tool = self.create_tool_call(
            "get_learning_activity_summary",
            call_id="call_2"
        )

        client.chat.completions.create.side_effect = [
            self.create_response(
                tool_calls=[first_tool, second_tool]
            ),
            self.create_response(
                content="Your learning summary is ready."
            )
        ]

        result = run_groq_agent(self.messages)

        self.assertEqual(
            result,
            "Your learning summary is ready."
        )

        self.assertEqual(mock_execute.call_count, 2)

        self.assertEqual(
            client.chat.completions.create.call_count,
            2
        )

    # -----------------------------------------------------
    # Conversation History Tests
    # -----------------------------------------------------

    @patch("agent.execution_guard.execute_agent_tool")
    @patch("agent.smartstudy_agent.os.getenv")
    @patch("agent.smartstudy_agent.Groq")
    def test_tool_results_added_to_conversation(
        self,
        mock_groq,
        mock_getenv,
        mock_execute
    ):

        mock_getenv.return_value = "test-api-key"

        mock_execute.return_value = self.mock_tool_result

        client = mock_groq.return_value

        tool_call = self.create_tool_call(
            "get_quiz_performance_summary",
            call_id="call_123"
        )

        client.chat.completions.create.side_effect = [
            self.create_response(tool_calls=[tool_call]),
            self.create_response(content="Final answer")
        ]

        run_groq_agent(self.messages)

        tool_messages = [
            message
            for message in self.messages
            if message["role"] == "tool"
        ]

        self.assertEqual(len(tool_messages), 1)

        self.assertEqual(
            tool_messages[0]["tool_call_id"],
            "call_123"
        )

        self.assertEqual(
            json.loads(tool_messages[0]["content"]),
            self.mock_tool_result
        )

    # -----------------------------------------------------
    # Duplicate Tool Prevention Tests
    # -----------------------------------------------------

    @patch("agent.execution_guard.execute_agent_tool")
    @patch("agent.smartstudy_agent.os.getenv")
    @patch("agent.smartstudy_agent.Groq")
    def test_duplicate_tool_calls_are_cached(
        self,
        mock_groq,
        mock_getenv,
        mock_execute
    ):

        mock_getenv.return_value = "test-api-key"

        mock_execute.return_value = self.mock_tool_result

        client = mock_groq.return_value

        first_tool = self.create_tool_call(
            "get_quiz_performance_summary",
            call_id="call_1"
        )

        second_tool = self.create_tool_call(
            "get_quiz_performance_summary",
            call_id="call_2"
        )

        client.chat.completions.create.side_effect = [
            self.create_response(tool_calls=[first_tool]),
            self.create_response(tool_calls=[second_tool]),
            self.create_response(content="Final answer")
        ]

        result = run_groq_agent(self.messages)

        self.assertEqual(result, "Final answer")

        mock_execute.assert_called_once()

        self.assertEqual(
            client.chat.completions.create.call_count,
            3
        )

    # -----------------------------------------------------
    # Execution Round Limit Tests
    # -----------------------------------------------------

    @patch("agent.execution_guard.execute_agent_tool")
    @patch("agent.smartstudy_agent.os.getenv")
    @patch("agent.smartstudy_agent.Groq")
    def test_maximum_tool_rounds(
        self,
        mock_groq,
        mock_getenv,
        mock_execute
    ):

        mock_getenv.return_value = "test-api-key"

        mock_execute.return_value = {"success": True}

        client = mock_groq.return_value

        responses = []

        for round_number in range(MAX_TOOL_ROUNDS):

            tool_call = self.create_tool_call(
                "get_personalized_study_plan",
                {"total_minutes": round_number + 1},
                call_id=f"call_{round_number}"
            )

            responses.append(
                self.create_response(tool_calls=[tool_call])
            )

        responses.append(
            self.create_response(
                content="Final answer after reaching the round limit."
            )
        )

        client.chat.completions.create.side_effect = responses

        result = run_groq_agent(self.messages)

        self.assertEqual(
            result,
            "Final answer after reaching the round limit."
        )

        self.assertEqual(
            client.chat.completions.create.call_count,
            MAX_TOOL_ROUNDS + 1
        )

        self.assertEqual(
            mock_execute.call_count,
            MAX_TOOL_ROUNDS
        )

        final_call = (
            client.chat.completions.create.call_args
        )

        self.assertNotIn("tools", final_call.kwargs)

    # -----------------------------------------------------
    # Execution Budget Tests
    # -----------------------------------------------------

    @patch("agent.execution_guard.execute_agent_tool")
    @patch("agent.smartstudy_agent.os.getenv")
    @patch("agent.smartstudy_agent.Groq")
    def test_maximum_tool_call_budget(
        self,
        mock_groq,
        mock_getenv,
        mock_execute
    ):

        mock_getenv.return_value = "test-api-key"

        mock_execute.return_value = {"success": True}

        client = mock_groq.return_value

        tool_calls = []

        for number in range(MAX_TOOL_CALLS + 1):

            tool_calls.append(
                self.create_tool_call(
                    "get_personalized_study_plan",
                    {"total_minutes": number + 1},
                    call_id=f"call_{number}"
                )
            )

        client.chat.completions.create.side_effect = [
            self.create_response(tool_calls=tool_calls),
            self.create_response(
                content="Final answer after reaching the tool limit."
            )
        ]

        result = run_groq_agent(self.messages)

        self.assertEqual(
            result,
            "Final answer after reaching the tool limit."
        )

        self.assertEqual(
            mock_execute.call_count,
            MAX_TOOL_CALLS
        )

        self.assertEqual(
            client.chat.completions.create.call_count,
            2
        )

        tool_messages = [
            message
            for message in self.messages
            if message["role"] == "tool"
        ]

        self.assertEqual(
            len(tool_messages),
            MAX_TOOL_CALLS + 1
        )

        last_result = json.loads(
            tool_messages[-1]["content"]
        )

        self.assertEqual(
            last_result["error_type"],
            "execution_limit"
        )

    # -----------------------------------------------------
    # Invalid Tool Argument Tests
    # -----------------------------------------------------

    @patch("agent.execution_guard.execute_agent_tool")
    @patch("agent.smartstudy_agent.os.getenv")
    @patch("agent.smartstudy_agent.Groq")
    def test_invalid_tool_arguments(
        self,
        mock_groq,
        mock_getenv,
        mock_execute
    ):

        mock_getenv.return_value = "test-api-key"

        client = mock_groq.return_value

        tool_call = self.create_tool_call(
            "get_personalized_study_plan",
            {"total_minutes": 0}
        )

        client.chat.completions.create.side_effect = [
            self.create_response(tool_calls=[tool_call]),
            self.create_response(
                content="Please provide valid study time."
            )
        ]

        result = run_groq_agent(self.messages)

        self.assertEqual(
            result,
            "Please provide valid study time."
        )

        mock_execute.assert_not_called()

        tool_messages = [
            message
            for message in self.messages
            if message["role"] == "tool"
        ]

        error_result = json.loads(
            tool_messages[0]["content"]
        )

        self.assertEqual(
            error_result["error_type"],
            "validation_error"
        )

    # -----------------------------------------------------
    # Agent Entry Point Tests
    # -----------------------------------------------------

    @patch("agent.smartstudy_agent.run_groq_agent")
    def test_groq_provider_routing(self, mock_agent):

        mock_agent.return_value = "Groq response"

        result = run_agent(
            "Explain BFS.",
            provider="groq"
        )

        self.assertEqual(result, "Groq response")

        mock_agent.assert_called_once()

        messages = mock_agent.call_args.args[0]

        self.assertEqual(messages[0]["role"], "system")
        self.assertEqual(messages[1]["role"], "user")
        self.assertEqual(
            messages[1]["content"],
            "Explain BFS."
        )

    @patch("agent.smartstudy_agent.os.getenv")
    @patch("agent.smartstudy_agent.Groq")
    def test_missing_api_key(
        self,
        mock_groq,
        mock_getenv
    ):

        mock_getenv.return_value = None

        with self.assertRaisesRegex(
            ValueError,
            "GROQ_API_KEY is missing"
        ):

            run_groq_agent(self.messages)

        mock_groq.assert_not_called()
    # -----------------------------------------------------
    # Incomplete Workflow Response Tests
    # -----------------------------------------------------

    @patch("agent.smartstudy_agent.MAX_TOOL_ROUNDS", 1)
    @patch("agent.execution_guard.execute_agent_tool")
    @patch("agent.smartstudy_agent.os.getenv")
    @patch("agent.smartstudy_agent.Groq")
    def test_final_instruction_after_round_limit(
        self,
        mock_groq,
        mock_getenv,
        mock_execute
    ):

        mock_getenv.return_value = "test-api-key"
        mock_execute.return_value = self.mock_tool_result

        client = mock_groq.return_value

        tool_call = self.create_tool_call(
            "get_quiz_performance_summary"
        )

        client.chat.completions.create.side_effect = [
            self.create_response(tool_calls=[tool_call]),
            self.create_response(content="Partial answer.")
        ]

        run_groq_agent(self.messages)

        final_request = (
            client.chat.completions.create.call_args.kwargs
        )

        self.assertEqual(
            final_request["messages"][-1],
            {
                "role": "user",
                "content": FINAL_RESPONSE_INSTRUCTION
            }
        )

        self.assertNotIn("tools", final_request)

        self.assertEqual(
            client.chat.completions.create.call_count,
            2
        )

    @patch("agent.execution_guard.execute_agent_tool")
    @patch("agent.smartstudy_agent.os.getenv")
    @patch("agent.smartstudy_agent.Groq")
    def test_final_instruction_after_tool_budget(
        self,
        mock_groq,
        mock_getenv,
        mock_execute
    ):

        mock_getenv.return_value = "test-api-key"
        mock_execute.return_value = {"success": True}

        client = mock_groq.return_value

        tool_calls = [
            self.create_tool_call(
                "get_personalized_study_plan",
                {"total_minutes": number + 1},
                call_id=f"call_{number}"
            )
            for number in range(MAX_TOOL_CALLS + 1)
        ]

        client.chat.completions.create.side_effect = [
            self.create_response(tool_calls=tool_calls),
            self.create_response(content="Partial answer.")
        ]

        run_groq_agent(self.messages)

        final_request = (
            client.chat.completions.create.call_args.kwargs
        )

        self.assertEqual(
            final_request["messages"][-1]["content"],
            FINAL_RESPONSE_INSTRUCTION
        )

        self.assertNotIn("tools", final_request)

        self.assertEqual(
            mock_execute.call_count,
            MAX_TOOL_CALLS
        )

        self.assertEqual(
            client.chat.completions.create.call_count,
            2
        )

    @patch("agent.smartstudy_agent.MAX_TOOL_ROUNDS", 1)
    @patch("agent.execution_guard.execute_agent_tool")
    @patch("agent.smartstudy_agent.os.getenv")
    @patch("agent.smartstudy_agent.Groq")
    def test_partial_workflow_preserves_successful_results(
        self,
        mock_groq,
        mock_getenv,
        mock_execute
    ):

        mock_getenv.return_value = "test-api-key"

        mock_execute.side_effect = [
            self.mock_tool_result,
            RuntimeError("Simulated planning failure")
        ]

        client = mock_groq.return_value

        progress_tool = self.create_tool_call(
            "get_quiz_performance_summary",
            call_id="call_progress"
        )

        planning_tool = self.create_tool_call(
            "get_daily_study_schedule",
            {
                "minutes_per_day": 45,
                "number_of_days": 3
            },
            call_id="call_schedule"
        )

        client.chat.completions.create.side_effect = [
            self.create_response(
                tool_calls=[progress_tool, planning_tool]
            ),
            self.create_response(
                content="Partial learning report."
            )
        ]

        run_groq_agent(self.messages)

        final_request = (
            client.chat.completions.create.call_args.kwargs
        )

        tool_messages = [
            message
            for message in final_request["messages"]
            if message["role"] == "tool"
        ]

        self.assertEqual(len(tool_messages), 2)

        self.assertEqual(
            tool_messages[0]["tool_call_id"],
            "call_progress"
        )

        self.assertEqual(
            json.loads(tool_messages[0]["content"]),
            self.mock_tool_result
        )

        self.assertEqual(
            tool_messages[1]["tool_call_id"],
            "call_schedule"
        )

        failed_result = json.loads(
            tool_messages[1]["content"]
        )

        self.assertFalse(failed_result["success"])

        self.assertEqual(
            final_request["messages"][-1]["content"],
            FINAL_RESPONSE_INSTRUCTION
        )

        self.assertNotIn("tools", final_request)

    @patch("agent.smartstudy_agent.os.getenv")
    @patch("agent.smartstudy_agent.Groq")
    def test_direct_response_has_no_limit_instruction(
        self,
        mock_groq,
        mock_getenv
    ):

        mock_getenv.return_value = "test-api-key"

        client = mock_groq.return_value

        client.chat.completions.create.return_value = (
            self.create_response(
                content="A primary key uniquely identifies a row."
            )
        )

        result = run_groq_agent(self.messages)

        self.assertEqual(
            result,
            "A primary key uniquely identifies a row."
        )

        self.assertFalse(
            any(
                message.get("content")
                == FINAL_RESPONSE_INSTRUCTION
                for message in self.messages
            )
        )

        client.chat.completions.create.assert_called_once()

if __name__ == "__main__":
    unittest.main()