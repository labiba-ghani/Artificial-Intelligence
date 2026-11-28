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
            "Retrieve comprehensive student progress, including "
            "overall quiz performance, topic scores, topic assessments "
            "and the lowest adequately assessed topic. "
            "Prefer this tool for comprehensive progress analysis. "
            "Do not separately retrieve quiz summaries or topic "
            "assessments when this result already provides them."
        ),
    ),

    # 2. Study tips
    create_tool_schema(
        name="get_study_tips",
        description=(
            "Retrieve general study tips for one specific topic. "
            "Use for topic-specific study advice, not personalized "
            "performance analysis."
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
            "incorrect answers and overall quiz accuracy. "
            "Use for standalone quiz performance questions. "
            "Skip when student progress already provides these metrics."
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
            "quiz attempts to analyze performance trends. "
            "Use when improvement or decline over time is requested."
        ),
    ),

    # 6. Personalized recommendations
    create_tool_schema(
        name="get_personalized_recommendations",
        description=(
            "Retrieve personalized revision recommendations "
            "ordered by priority using actual quiz performance. "
            "Use for revision priorities and next study actions. "
            "High revision priority does not necessarily indicate "
            "a Weak learning classification."
        ),
    ),

    # 7. Learning topic assessment
    create_tool_schema(
        name="get_learning_topic_assessment",
        description=(
            "Retrieve topic accuracy, quiz attempt counts and "
            "classifications: Weak, Developing, Strong or "
            "Insufficient Data. Classification requires at least "
            "three attempts per topic. Skip when student progress "
            "already provides the required assessments."
        ),
    ),

    # 8. Adaptive quiz plans
    create_tool_schema(
        name="get_adaptive_quiz_plans",
        description=(
            "Retrieve recommended quiz difficulties for all "
            "topics in the assessed learning history in one call. "
            "Prefer this tool when difficulty recommendations "
            "are requested for multiple topics instead of "
            "calling the topic-specific difficulty tool repeatedly."
        ),
    ),

    # 9. Topic-specific quiz difficulty
    create_tool_schema(
        name="get_topic_quiz_difficulty",
        description=(
            "Determine the recommended quiz difficulty for one "
            "specific topic using learning history. "
            "New topics default to easy difficulty. "
            "For multiple topics, prefer get_adaptive_quiz_plans."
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
            "Generate personalized study sessions with exact "
            "time allocations and recommended activities based "
            "on actual learning performance. "
            "Use whenever a personalized total-duration study "
            "plan is requested. Preserve returned allocations "
            "and prioritize this tool within complex workflows."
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
            "Generate a personalized multi-day study schedule "
            "with exact daily time allocations and activities. "
            "Use whenever a personalized daily, weekly or "
            "multi-day schedule is requested. Prioritize this "
            "tool within complex workflows and preserve its "
            "returned session durations. Do not invent a "
            "schedule when this tool has not returned a result."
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