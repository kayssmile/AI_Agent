"""Typed data models for agent evaluations."""

from typing import Literal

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
    expected_any: list[str] = Field(default_factory=list)
    category: Literal["golden", "secondary", "negative"]


class ResponseEvalDatapoint(BaseModel):
    """One Laminar-style evaluation datapoint."""

    data: ResponseEvalData
    target: ResponseEvalTarget


class MultiTurnEvalData(BaseModel):
    name: str
    messages: list[ChatMessage] = Field(min_length=2)


class MultiTurnEvalTarget(BaseModel):
    category: Literal["context-recall", "conversation-continuation", "negative"]
    expected_contains: list[str] = Field(default_factory=list)
    expected_any: list[str] = Field(default_factory=list)
    forbidden_contains: list[str] = Field(default_factory=list)


class MultiTurnEvalDatapoint(BaseModel):
    data: MultiTurnEvalData
    target: MultiTurnEvalTarget
