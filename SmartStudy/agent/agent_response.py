from dataclasses import dataclass
from typing import Literal


AgentStatus = Literal["success", "partial", "failed"]


@dataclass(frozen=True, slots=True)
class AgentResponse:
    """Structured result returned by the SmartStudy agent."""

    answer: str
    provider: str
    status: AgentStatus
    sources: tuple[dict, ...] = ()
    study_mode: str = "general"

    @property
    def can_save_history(self) -> bool:
        """Determine whether usable learning content is available."""

        return (
            self.status in ("success", "partial")
            and isinstance(self.answer, str)
            and bool(self.answer.strip())
        )
