from datetime import datetime, timezone
from typing import Any

from pydantic import BaseModel, Field


class ToolExecution(BaseModel):
    iteration: int
    tool: str
    arguments: dict[str, Any] = Field(default_factory=dict)
    success: bool
    result: dict[str, Any] = Field(default_factory=dict)


class SupportReport(BaseModel):
    status: str
    customer_request: str
    goal: str
    investigation_summary: list[str] = Field(default_factory=list)
    tools_used: list[str] = Field(default_factory=list)
    execution_trace: list[ToolExecution] = Field(default_factory=list)
    support_ticket: dict[str, Any] | None = None
    final_response: str
    generated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
