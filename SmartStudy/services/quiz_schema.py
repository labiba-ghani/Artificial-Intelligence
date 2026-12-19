"""Structured response schema for AI-generated quizzes."""

QUIZ_RESPONSE_SCHEMA = {
    "type": "object",
    "properties": {
        "question": {
            "type": "string",
            "minLength": 1,
            "description": (
                "The question stem only. "
                "Do not include answer options."
            ),
        },
        "options": {
            "type": "array",
            "minItems": 4,
            "maxItems": 4,
            "items": {
                "type": "string",
                "minLength": 1,
            },
        },
        "correct_answer": {
            "type": "integer",
            "minimum": 0,
            "maximum": 3,
        },
        "explanation": {
            "type": "string",
            "minLength": 1,
        },
    },
    "required": [
        "question",
        "options",
        "correct_answer",
        "explanation",
    ],
    "additionalProperties": False,
}


QUIZ_GENERATION_SCHEMA = {
    "anyOf": [
        QUIZ_RESPONSE_SCHEMA,
        {
            "type": "object",
            "properties": {
                "error": {
                    "type": "string",
                    "enum": [
                        "insufficient_topic_evidence",
                    ],
                },
            },
            "required": ["error"],
            "additionalProperties": False,
        },
    ],
}