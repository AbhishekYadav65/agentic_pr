from pydantic import BaseModel, Field
from typing import Dict, Any, List, Optional
from datetime import datetime

class Plan(BaseModel):
    goal: str
    plan: List[Dict[str, Any]]
    estimated_completion_time: str
    success_criteria: List[str]

class ExecutionResult(BaseModel):
    goal: str
    results: List[Dict[str, Any]]
    success: bool
    timestamp: float
    error: Optional[str] = None

class Evaluation(BaseModel):
    execution_id: str
    goal: str
    success: bool
    feedback: Dict[str, Any]
    timestamp: float = Field(default_factory=lambda: datetime.now().timestamp())

class LearningResult(BaseModel):
    evaluation_id: str
    goal: str
    insights: List[str]
    trend: Dict[str, Any]
    timestamp: float = Field(default_factory=lambda: datetime.now().timestamp())

class User(BaseModel):
    username: str
    email: str
    hashed_password: str
    created_at: float = Field(default_factory=lambda: datetime.now().timestamp())
    last_login: Optional[float] = None