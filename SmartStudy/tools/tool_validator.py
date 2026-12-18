# ---------------------------------------------------------
# SmartStudy - Agent Tool Argument Validator
# Phase 12: Advanced Agentic AI Workflows
# ---------------------------------------------------------

import unicodedata

from tools.tool_schemas import TOOL_SCHEMAS


MAX_TOOL_STRING_LENGTH = 200


# Map each tool name to its parameter schema.
TOOL_PARAMETER_SCHEMAS = {
    schema["function"]["name"]: schema["function"]["parameters"]
    for schema in TOOL_SCHEMAS
}


def validate_tool_arguments(name, arguments=None):
    """
    Validate tool arguments against the centralized
    tool parameter schemas.

    Returns:
        A dictionary containing validated arguments.

    Raises:
        ValueError if the tool or arguments are invalid,
        or if a parameter schema type is unsupported.
    """

    # Reject malformed or unregistered tool names.
    if (
        not isinstance(name, str)
        or name not in TOOL_PARAMETER_SCHEMAS
    ):
        raise ValueError("Unknown tool.")

    # Normalize missing arguments.
    if arguments is None:
        arguments = {}

    # Arguments must be provided as a dictionary.
    if not isinstance(arguments, dict):
        raise ValueError(
            "Tool arguments must be a dictionary."
        )

    schema = TOOL_PARAMETER_SCHEMAS[name]

    properties = schema.get("properties", {})
    required = schema.get("required", [])

    # Check required arguments.
    for parameter in required:

        if parameter not in arguments:
            raise ValueError(
                f"Missing required argument: {parameter}"
            )

    # Reject unexpected arguments.
    for parameter in arguments:

        if parameter not in properties:
            raise ValueError(
                f"Unexpected argument: {parameter}"
            )

    # Validate individual argument values.
    for parameter, value in arguments.items():

        rules = properties[parameter]
        expected_type = rules.get("type")

        # Validate string arguments.
        if expected_type == "string":

            if not isinstance(value, str):
                raise ValueError(
                    f"{parameter} must be a string."
                )

            if not value.strip():
                raise ValueError(
                    f"{parameter} cannot be empty."
                )

            maximum_length = rules.get(
                "maxLength",
                MAX_TOOL_STRING_LENGTH,
            )

            if len(value) > maximum_length:
                raise ValueError(
                    f"{parameter} exceeds the maximum allowed length."
                )

            if any(
                unicodedata.category(character) in ("Cc", "Cf", "Cs")
                for character in value
            ):
                raise ValueError(
                    f"{parameter} contains unsupported control characters."
                )

        # Validate integer arguments.
        elif expected_type == "integer":

            if isinstance(value, bool) or not isinstance(value, int):
                raise ValueError(
                    f"{parameter} must be an integer."
                )

        # Reject unsupported or missing schema types.
        else:
            raise ValueError(
                f"Unsupported parameter type for {parameter}."
            )

        # Validate minimum allowed values.
        if "minimum" in rules:

            if value < rules["minimum"]:
                raise ValueError(
                    f"{parameter} must be at least "
                    f"{rules['minimum']}."
                )

        # Validate maximum allowed values.
        if "maximum" in rules:

            if value > rules["maximum"]:
                raise ValueError(
                    f"{parameter} must not exceed "
                    f"{rules['maximum']}."
                )

    return dict(arguments)