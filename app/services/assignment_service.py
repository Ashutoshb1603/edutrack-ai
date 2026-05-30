from sqlalchemy.orm import Session
from fastapi import HTTPException

from app.models.assignment import Assignment
from app.models.submission import Submission
from app.models.ai_feedback import AIFeedback
from app.schemas.course import SubmissionCreate
from app.services import anthropic_service


def submit_assignment(db: Session, assignment_id: int, student_id: int, data: SubmissionCreate) -> Submission:
    assignment = db.query(Assignment).filter(Assignment.id == assignment_id).first()
    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")

    # Save submission
    submission = Submission(
        assignment_id=assignment_id,
        student_id=student_id,
        submission_text=data.submission_text,
    )
    db.add(submission)
    db.commit()
    db.refresh(submission)

    # Auto-evaluate with Claude
    try:
        result = anthropic_service.evaluate_assignment(
            assignment_title=assignment.title,
            assignment_description=assignment.description or "",
            submission_text=data.submission_text,
        )
        feedback_record = AIFeedback(
            submission_id=submission.id,
            score=result["score"],
            feedback=result["feedback"],
        )
        db.add(feedback_record)
        db.commit()
    except Exception:
        # Evaluation failure should not block submission
        pass

    return submission


def get_student_submissions(db: Session, student_id: int) -> list[Submission]:
    return db.query(Submission).filter(Submission.student_id == student_id).all()


def get_assignment_submissions(db: Session, assignment_id: int, teacher_id: int) -> list[Submission]:
    """Teachers can view all submissions for their assignments."""
    assignment = db.query(Assignment).filter(Assignment.id == assignment_id).first()
    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")
    # Verify this assignment belongs to a course owned by this teacher
    if assignment.course.teacher_id != teacher_id:
        raise HTTPException(status_code=403, detail="Access denied")
    return db.query(Submission).filter(Submission.assignment_id == assignment_id).all()
