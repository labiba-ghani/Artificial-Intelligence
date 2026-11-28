# ---------------------------------------------------------
# SmartStudy - Centralized Agent Tool Schemas
# Phase 12: Advanced Agentic AI Workflows
# ---------------------------------------------------------


def create_tool_schema(
    name,
    description,
    properties=None,
    required=None
):
    """Create a reusable function tool schema."""

    return {
        "type": "function",
        "function": {
            "name": name,
            "description": description,
            "parameters": {
                "type": "object",
                "properties": properties or {},
                "required": required or [],
                "additionalProperties": False,
            },
        },
    }


TOOL_SCHEMAS = [

    # 1. Student progress
    create_tool_schema(
        name="get_student_progress",
        description=(
            "Retrieve the student's actual learning progress, "
            "topic scores, overall performance and lowest "
            "adequately assessed topic."
        ),
    ),

    # 2. Study tips
    create_tool_schema(
        name="get_study_tips",
        description=(
            "Retrieve study tips for a specific learning topic."
        ),
        properties={
            "topic": {
                "type": "string",
                "description": "Name of the learning topic.",
            },
        },
        required=["topic"],
    ),

    # 3. Quiz performance summary
    create_tool_schema(
        name="get_quiz_performance_summary",
        description=(
            "Retrieve total quiz attempts, correct answers, "
            "incorrect answers and overall quiz accuracy."
        ),
    ),

    # 4. Learning activity summary
    create_tool_schema(
        name="get_learning_activity_summary",
        description=(
            "Retrieve counts of general questions, document "
            "questions, quizzes and total learning interactions."
        ),
    ),

    # 5. Quiz performance trend
    create_tool_schema(
        name="get_quiz_performance_trend",
        description=(
            "Retrieve cumulative quiz accuracy over successive "
            "quiz attempts to analyze performance trends."
        ),
    ),

    # 6. Personalized recommendations
    create_tool_schema(
        name="get_personalized_recommendations",
        description=(
            "Retrieve personalized revision recommendations "
            "ordered by priority using actual quiz performance. "
            "Recommendation priority does not necessarily "
            "indicate a reliable learning classification."
        ),
    ),

    # 7. Learning topic assessment
    create_tool_schema(
        name="get_learning_topic_assessment",
        description=(
            "Retrieve topic accuracy, quiz attempt counts "
            "and learning classifications: Weak, Developing, "
            "Strong or Insufficient Data. Requires at least "
            "three attempts for performance classification."
        ),
    ),

    # 8. Adaptive quiz plans
    create_tool_schema(
        name="get_adaptive_quiz_plans",
        description=(
            "Retrieve personalized quiz difficulty plans "
            "for topics in the student's learning history."
        ),
    ),

    # 9. Topic-specific quiz difficulty
    create_tool_schema(
        name="get_topic_quiz_difficulty",
        description=(
            "Determine the recommended quiz difficulty "
            "for a specific topic using learning history. "
            "New topics default to easy difficulty."
        ),
        properties={
            "topic": {
                "type": "string",
                "description": "Name of the learning topic.",
            },
        },
        required=["topic"],
    ),

    # 10. Personalized study plan
    create_tool_schema(
        name="get_personalized_study_plan",
        description=(
            "Generate personalized study sessions with "
            "time allocations and recommended activities "
            "based on actual learning performance."
        ),
        properties={
            "total_minutes": {
                "type": "integer",
                "description": "Total available study time in minutes.",
                "minimum": 1,
                "maximum": 1440,
                "default": 60,
            },
        },
    ),

    # 11. Multi-day study schedule
    create_tool_schema(
        name="get_daily_study_schedule",
        description=(
            "Generate a balanced multi-day personalized "
            "study schedule using actual learning history."
        ),
        properties={
            "minutes_per_day": {
                "type": "integer",
                "description": "Available study minutes per day.",
                "minimum": 1,
                "maximum": 1440,
                "default": 60,
            },
            "number_of_days": {
                "type": "integer",
                "description": "Number of days in the study schedule.",
                "minimum": 1,
                "maximum": 30,
                "default": 7,
            },
        },
    ),
]