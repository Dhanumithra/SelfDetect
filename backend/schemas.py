from typing import Literal
from pydantic import BaseModel, Field

Domain = Literal["general", "academic", "blog", "technical"]
Mode = Literal["academic", "conversational", "concise"]

class AnalyzeRequest(BaseModel):
    text: str = Field(max_length=50_000)
    domain: Domain = "general"

class HumanizeRequest(AnalyzeRequest):
    mode: Mode = "conversational"

class SignalOut(BaseModel):
    key: str
    name: str
    score: float
    weight: float
    contribution: float
    raw: dict
    explanation: str

class SentenceOut(BaseModel):
    text: str
    start: int
    end: int
    words: int
    risk: float
    reasons: list[str]

class AnalyzeResponse(BaseModel):
    score: int
    band: list[int]
    label: str
    word_count: int
    domain: Domain
    warnings: list[str]
    sentences: list[SentenceOut]
    signals: list[SignalOut]

class Change(BaseModel):
    rule: str
    before: str
    after: str

class Preservation(BaseModel):
    similarity: float
    alerts: list[str]

class DiffPart(BaseModel):
    op: Literal["same", "added", "removed"]
    text: str

class HumanizeResponse(BaseModel):
    text: str
    changes: list[Change]
    preservation: Preservation
    diff: list[DiffPart]
    before: AnalyzeResponse
    after: AnalyzeResponse
