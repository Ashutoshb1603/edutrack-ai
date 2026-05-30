from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.user import User
from app.schemas.course import (
    CourseCreate, CourseUpdate, CourseOut,
    LessonCreate, LessonOut,
    ProgressOut,
)
from app.services import course_service
from app.services.auth_service import get_current_user, require_teacher, require_student

router = APIRouter(prefix="/courses", tags=["Courses"])


# ─── Public: List & detail ─────────────────────────────────────────────────────

@router.get("", response_model=List[CourseOut])
@router.get("/", response_model=List[CourseOut], include_in_schema=False)
def list_courses(db: Session = Depends(get_db)):
    return course_service.get_all_courses(db)


@router.get("/my-courses", response_model=List[CourseOut])
def my_courses(
    teacher: User = Depends(require_teacher),
    db: Session = Depends(get_db),
):
    return course_service.get_teacher_courses(db, teacher.id)


@router.get("/my-enrollments", response_model=List[CourseOut])
def my_enrollments(
    student: User = Depends(require_student),
    db: Session = Depends(get_db),
):
    return course_service.get_student_enrollments(db, student.id)


@router.get("/{course_id}", response_model=CourseOut)
def get_course(course_id: int, db: Session = Depends(get_db)):
    return course_service.get_course(db, course_id)


# ─── Teacher: Create / Update ─────────────────────────────────────────────────

@router.post("", response_model=CourseOut, status_code=201)
@router.post("/", response_model=CourseOut, status_code=201, include_in_schema=False)
def create_course(
    data: CourseCreate,
    teacher: User = Depends(require_teacher),
    db: Session = Depends(get_db),
):
    return course_service.create_course(db, data, teacher.id)


@router.patch("/{course_id}", response_model=CourseOut)
@router.put("/{course_id}", response_model=CourseOut, include_in_schema=False)
def update_course(
    course_id: int,
    data: CourseUpdate,
    teacher: User = Depends(require_teacher),
    db: Session = Depends(get_db),
):
    return course_service.update_course(db, course_id, data, teacher.id)


@router.delete("/{course_id}", status_code=204)
def delete_course(
    course_id: int,
    teacher: User = Depends(require_teacher),
    db: Session = Depends(get_db),
):
    course_service.delete_course(db, course_id, teacher.id)


# ─── Enrollment ───────────────────────────────────────────────────────────────

@router.post("/{course_id}/enroll", status_code=201)
def enroll(
    course_id: int,
    student: User = Depends(require_student),
    db: Session = Depends(get_db),
):
    course_service.enroll_student(db, course_id, student.id)
    return {"message": "Enrolled successfully", "course_id": course_id}


# ─── Lessons ──────────────────────────────────────────────────────────────────

@router.get("/{course_id}/lessons", response_model=List[LessonOut])
def get_lessons(
    course_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    lessons = course_service.get_course_lessons(db, course_id)
    if current_user.role.value == "student":
        from app.models.lesson_progress import LessonProgress
        done_ids = {
            p.lesson_id
            for p in db.query(LessonProgress).filter(
                LessonProgress.student_id == current_user.id,
                LessonProgress.completed == True,
            ).all()
        }
        for lesson in lessons:
            lesson.completed = lesson.id in done_ids
    return lessons


@router.post("/{course_id}/lessons", response_model=LessonOut, status_code=201)
def add_lesson(
    course_id: int,
    data: LessonCreate,
    teacher: User = Depends(require_teacher),
    db: Session = Depends(get_db),
):
    return course_service.add_lesson(db, course_id, data, teacher.id)


@router.post("/{course_id}/lessons/{lesson_id}/complete")
def mark_complete(
    course_id: int,
    lesson_id: int,
    student: User = Depends(require_student),
    db: Session = Depends(get_db),
):
    course_service.mark_lesson_complete(db, lesson_id, student.id)
    return {"message": "Lesson marked as complete"}


# ─── Progress ─────────────────────────────────────────────────────────────────

@router.get("/{course_id}/progress", response_model=ProgressOut)
def get_progress(
    course_id: int,
    student: User = Depends(require_student),
    db: Session = Depends(get_db),
):
    return course_service.get_progress(db, course_id, student.id)
