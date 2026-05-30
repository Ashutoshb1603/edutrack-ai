from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session, joinedload
from typing import List

from app.database import get_db
from app.models.user import User
from app.models.submission import Submission
from app.models.ai_feedback import AIFeedback
from app.schemas.course import (
    AssignmentCreate, AssignmentOut,
    SubmissionCreate, SubmissionOut,
    SubmissionWithFeedbackOut, AIFeedbackOut,
)
from app.services import assignment_service, course_service
from app.services.auth_service import require_teacher, require_student, get_current_user

router = APIRouter(prefix="/assignments", tags=["Assignments"])


@router.post("/course/{course_id}", response_model=AssignmentOut, status_code=201)
def create_assignment(
    course_id: int,
    data: AssignmentCreate,
    teacher: User = Depends(require_teacher),
    db: Session = Depends(get_db),
):
    return course_service.create_assignment(db, course_id, data, teacher.id)


@router.get("/course/{course_id}", response_model=List[AssignmentOut])
def list_course_assignments(
    course_id: int,
    db: Session = Depends(get_db),
):
    return course_service.get_course_assignments(db, course_id)


@router.get("/my-submissions", response_model=List[SubmissionWithFeedbackOut])
def my_submissions(
    student: User = Depends(require_student),
    db: Session = Depends(get_db),
):
    submissions = (
        db.query(Submission)
        .options(joinedload(Submission.assignment), joinedload(Submission.ai_feedback))
        .filter(Submission.student_id == student.id)
        .order_by(Submission.submitted_at.desc())
        .all()
    )
    result = []
    for s in submissions:
        result.append(SubmissionWithFeedbackOut(
            id=s.id,
            assignment_id=s.assignment_id,
            student_id=s.student_id,
            submission_text=s.submission_text,
            submitted_at=s.submitted_at,
            assignment_title=s.assignment.title if s.assignment else None,
            ai_feedback=s.ai_feedback,
        ))
    return result


@router.post("/{assignment_id}/submit", response_model=SubmissionOut, status_code=201)
def submit(
    assignment_id: int,
    data: SubmissionCreate,
    student: User = Depends(require_student),
    db: Session = Depends(get_db),
):
    return assignment_service.submit_assignment(db, assignment_id, student.id, data)


@router.get("/{assignment_id}/feedback", response_model=AIFeedbackOut)
def get_feedback(
    assignment_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    sub = db.query(Submission).filter(
        Submission.assignment_id == assignment_id,
        Submission.student_id == current_user.id,
    ).first()
    if not sub:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Submission not found")
    feedback = db.query(AIFeedback).filter(AIFeedback.submission_id == sub.id).first()
    if not feedback:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Feedback not available yet")
    return feedback


@router.get("/{assignment_id}/submissions", response_model=List[SubmissionOut])
def list_submissions(
    assignment_id: int,
    teacher: User = Depends(require_teacher),
    db: Session = Depends(get_db),
):
    return assignment_service.get_assignment_submissions(db, assignment_id, teacher.id)
