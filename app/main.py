from fastapi import FastAPI, Request, Depends
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
import os

from app.config import settings
from app.database import Base, engine
from app.api import auth, courses, assignments, ai
import app.models  # noqa: F401 — ensure models are registered before create_all

# Create tables (use Alembic in production instead)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.APP_NAME,
    description="AI-powered Learning Management System",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Static files & templates
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
app.mount("/static", StaticFiles(directory=os.path.join(BASE_DIR, "static")), name="static")
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))

# Register API routers
app.include_router(auth.router)
app.include_router(courses.router)
app.include_router(assignments.router)
app.include_router(ai.router)


# ─── Page Routes (HTML) ───────────────────────────────────────────────────────

@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse("home.html", {"request": request, "app_name": settings.APP_NAME})


@app.get("/login", response_class=HTMLResponse)
def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})


@app.get("/register", response_class=HTMLResponse)
def register_page(request: Request):
    return templates.TemplateResponse("register.html", {"request": request})


@app.get("/courses-page", response_class=HTMLResponse)
def courses_page(request: Request):
    return templates.TemplateResponse("courses.html", {"request": request})


@app.get("/course/{course_id}", response_class=HTMLResponse)
def course_detail_page(request: Request, course_id: int):
    return templates.TemplateResponse("course_detail.html", {"request": request, "course_id": course_id})


@app.get("/my-courses", response_class=HTMLResponse)
def my_courses_page(request: Request):
    return templates.TemplateResponse("my_courses.html", {"request": request})


@app.get("/assignments-page", response_class=HTMLResponse)
def assignments_page(request: Request):
    return templates.TemplateResponse("assignments.html", {"request": request})


@app.get("/ai-feedback", response_class=HTMLResponse)
def ai_feedback_page(request: Request):
    return templates.TemplateResponse("ai_feedback.html", {"request": request})


@app.get("/tutor", response_class=HTMLResponse)
def tutor_page(request: Request):
    return templates.TemplateResponse("ai_tutor.html", {"request": request})


@app.get("/dashboard/teacher", response_class=HTMLResponse)
def teacher_dashboard(request: Request):
    return templates.TemplateResponse("teacher_dashboard.html", {"request": request})


@app.get("/dashboard/student", response_class=HTMLResponse)
def student_dashboard(request: Request):
    return templates.TemplateResponse("student_dashboard.html", {"request": request})
