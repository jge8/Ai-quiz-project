from typing import Dict, List, Literal, Optional
from pydantic import BaseModel, Field


class QuizQuestion(BaseModel):
    id: int = Field(..., ge=1)
    question: str = Field(..., min_length=1)
    options: Dict[Literal["A", "B", "C", "D"], str]
    correct_answer: Literal["A", "B", "C", "D"]
    explanation: str = Field(..., min_length=1)


class QuizPayload(BaseModel):
    title: str = Field(..., min_length=1)
    difficulty: Literal["easy", "medium", "hard"]
    num_questions: int = Field(..., ge=1, le=25)
    questions: List[QuizQuestion]
