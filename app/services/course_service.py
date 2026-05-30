from sqlalchemy.orm import Session, joinedload
from fastapi import HTTPException
from datetime import datetime, timezone

from app.models.course import Course
from app.models.enrollment import Enrollment
from app.models.lesson import Lesson
from app.models.lesson_progress import LessonProgress
from app.models.assignment import Assignment
from app.schemas.course import CourseCreate, CourseUpdate, LessonCreate, AssignmentCreate


def _course_to_dict(course: Course) -> dict:
    return {
        "id": course.id,
        "title": course.title,
        "description": course.description,
        "category": course.category,
        "is_published": course.is_published,
        "teacher_id": course.teacher_id,
        "teacher_name": course.teacher.full_name if course.teacher else None,
        "lesson_count": len(course.lessons) if course.lessons is not None else 0,
        "created_at": course.created_at,
    }


def create_course(db: Session, data: CourseCreate, teacher_id: int) -> dict:
    course = Course(
        title=data.title,
        description=data.description,
        category=data.category,
        is_published=data.is_published,
        teacher_id=teacher_id,
    )
    db.add(course)
    db.commit()
    db.refresh(course)
    # Re-query with relationships
    course = db.query(Course).options(
        joinedload(Course.teacher), joinedload(Course.lessons)
    ).filter(Course.id == course.id).first()
    return _course_to_dict(course)


def update_course(db: Session, course_id: int, data: CourseUpdate, teacher_id: int) -> dict:
    course = db.query(Course).filter(
        Course.id == course_id, Course.teacher_id == teacher_id
    ).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found or access denied")
    if data.title is not None:
        course.title = data.title
    if data.description is not None:
        course.description = data.description
    if data.category is not None:
        course.category = data.category
    if data.is_published is not None:
        course.is_published = data.is_published
    db.commit()
    course = db.query(Course).options(
        joinedload(Course.teacher), joinedload(Course.lessons)
    ).filter(Course.id == course.id).first()
    return _course_to_dict(course)


def delete_course(db: Session, course_id: int, teacher_id: int):
    course = db.query(Course).filter(
        Course.id == course_id, Course.teacher_id == teacher_id
    ).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found or access denied")
    db.delete(course)
    db.commit()


def get_all_courses(db: Session) -> list[dict]:
    courses = db.query(Course).options(
        joinedload(Course.teacher), joinedload(Course.lessons)
    ).filter(Course.is_published == True).all()
    return [_course_to_dict(c) for c in courses]


def get_course(db: Session, course_id: int) -> dict:
    course = db.query(Course).options(
        joinedload(Course.teacher), joinedload(Course.lessons)
    ).filter(Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    return _course_to_dict(course)


def get_teacher_courses(db: Session, teacher_id: int) -> list[dict]:
    courses = db.query(Course).options(
        joinedload(Course.teacher), joinedload(Course.lessons)
    ).filter(Course.teacher_id == teacher_id).all()
    return [_course_to_dict(c) for c in courses]


def get_student_enrollments(db: Session, student_id: int) -> list[dict]:
    enrollments = db.query(Enrollment).filter(
        Enrollment.student_id == student_id
    ).all()
    course_ids = [e.course_id for e in enrollments]
    courses = db.query(Course).options(
        joinedload(Course.teacher), joinedload(Course.lessons)
    ).filter(Course.id.in_(course_ids)).all()
    return [_course_to_dict(c) for c in courses]


def enroll_student(db: Session, course_id: int, student_id: int) -> Enrollment:
    existing = db.query(Enrollment).filter(
        Enrollment.student_id == student_id,
        Enrollment.course_id == course_id,
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="Already enrolled in this course")
    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    enrollment = Enrollment(student_id=student_id, course_id=course_id)
    db.add(enrollment)
    db.commit()
    db.refresh(enrollment)
    return enrollment


def add_lesson(db: Session, course_id: int, data: LessonCreate, teacher_id: int) -> Lesson:
    course = db.query(Course).filter(
        Course.id == course_id, Course.teacher_id == teacher_id
    ).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found or access denied")
    lesson = Lesson(course_id=course_id, title=data.title, content=data.content, order=data.order)
    db.add(lesson)
    db.commit()
    db.refresh(lesson)
    return lesson


def get_course_lessons(db: Session, course_id: int) -> list[Lesson]:
    return db.query(Lesson).filter(Lesson.course_id == course_id).order_by(Lesson.order).all()


def mark_lesson_complete(db: Session, lesson_id: int, student_id: int) -> LessonProgress:
    record = db.query(LessonProgress).filter(
        LessonProgress.lesson_id == lesson_id,
        LessonProgress.student_id == student_id,
    ).first()
    if record:
        record.completed = True
        record.completed_at = datetime.now(timezone.utc)
    else:
        record = LessonProgress(
            lesson_id=lesson_id,
            student_id=student_id,
            completed=True,
            completed_at=datetime.now(timezone.utc),
        )
        db.add(record)
    db.commit()
    db.refresh(record)
    return record


def get_progress(db: Session, course_id: int, student_id: int) -> dict:
    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    total = db.query(Lesson).filter(Lesson.course_id == course_id).count()
    if total == 0:
        return {"course_id": course_id, "course_title": course.title, "completed": 0, "total": 0, "percentage": 0.0}
    completed = db.query(LessonProgress).filter(
        LessonProgress.student_id == student_id,
        LessonProgress.lesson_id.in_(
            db.query(Lesson.id).filter(Lesson.course_id == course_id)
        ),
        LessonProgress.completed == True,
    ).count()
    return {
        "course_id": course_id,
        "course_title": course.title,
        "completed": completed,
        "total": total,
        "percentage": round((completed / total) * 100, 1),
    }


def create_assignment(db: Session, course_id: int, data: AssignmentCreate, teacher_id: int) -> Assignment:
    course = db.query(Course).filter(
        Course.id == course_id, Course.teacher_id == teacher_id
    ).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found or access denied")
    assignment = Assignment(
        course_id=course_id,
        title=data.title,
        description=data.description,
        due_date=data.due_date,
        max_score=data.max_score,
    )
    db.add(assignment)
    db.commit()
    db.refresh(assignment)
    return assignment


def get_course_assignments(db: Session, course_id: int) -> list[Assignment]:
    return db.query(Assignment).filter(Assignment.course_id == course_id).all()
