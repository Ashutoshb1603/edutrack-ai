from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime, date


class CourseCreate(BaseModel):
    title: str
    description: Optional[str] = None
    category: Optional[str] = None
    is_published: bool = False


class CourseUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None
    is_published: Optional[bool] = None


class CourseOut(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    category: Optional[str] = None
    is_published: bool = False
    teacher_id: int
    teacher_name: Optional[str] = None
    lesson_count: int = 0
    created_at: datetime

    model_config = {"from_attributes": True}


class LessonCreate(BaseModel):
    title: str
    content: Optional[str] = None
    order: int = 0


class LessonOut(BaseModel):
    id: int
    course_id: int
    title: str
    content: Optional[str] = None
    order: int = 0
    created_at: datetime
    completed: Optional[bool] = False

    model_config = {"from_attributes": True}


class AssignmentCreate(BaseModel):
    title: str
    description: Optional[str] = None
    due_date: Optional[date] = None
    max_score: int = 100


class AssignmentOut(BaseModel):
    id: int
    course_id: int
    title: str
    description: Optional[str] = None
    due_date: Optional[date] = None
    max_score: int = 100
    created_at: datetime

    model_config = {"from_attributes": True}


class SubmissionCreate(BaseModel):
    submission_text: str


class SubmissionOut(BaseModel):
    id: int
    assignment_id: int
    student_id: int
    submission_text: str
    submitted_at: datetime

    model_config = {"from_attributes": True}


class AIFeedbackNested(BaseModel):
    score: Optional[float] = None
    feedback: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class SubmissionWithFeedbackOut(BaseModel):
    id: int
    assignment_id: int
    student_id: int
    submission_text: str
    submitted_at: datetime
    assignment_title: Optional[str] = None
    ai_feedback: Optional[AIFeedbackNested] = None

    model_config = {"from_attributes": True}


class AIFeedbackOut(BaseModel):
    id: int
    submission_id: int
    score: Optional[float] = None
    feedback: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class ProgressOut(BaseModel):
    course_id: int
    course_title: str
    completed: int
    total: int
    percentage: float
