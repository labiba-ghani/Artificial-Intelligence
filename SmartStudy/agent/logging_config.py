# ---------------------------------------------------------
# SmartStudy - Agent Logging Configuration
# Phase 12: Advanced Agentic AI Workflows
# ---------------------------------------------------------

import logging


def configure_agent_logging():
    """
    Enable consistent SmartStudy agent logging without
    modifying the global logging configuration.
    """

    agent_logger = logging.getLogger("agent")

    agent_logger.setLevel(logging.INFO)

    # Prevent duplicate handlers during Streamlit reruns.
    if not agent_logger.handlers:

        handler = logging.StreamHandler()

        handler.setLevel(logging.INFO)

        formatter = logging.Formatter(
            "%(asctime)s | %(levelname)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )

        handler.setFormatter(formatter)

        agent_logger.addHandler(handler)

    # Prevent duplicate output through the root logger.
    agent_logger.propagate = False