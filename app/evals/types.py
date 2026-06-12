"""Typed data models for agent evaluations."""

from pydantic import BaseModel, Field

from app.agent.messages import ChatMessage


class ResponseEvalData(BaseModel):
    """Input data for one basic response evaluation."""

    name: str
    messages: list[ChatMessage] = Field(min_length=1)


class ResponseEvalTarget(BaseModel):
    """Expected behavior for one basic response evaluation."""

    expected_contains: list[str] = Field(default_factory=list)
    forbidden_contains: list[str] = Field(default_factory=list)
    category: str = "basic"


class ResponseEvalDatapoint(BaseModel):
    """One Laminar-style evaluation datapoint."""

    data: ResponseEvalData
    target: ResponseEvalTarget
