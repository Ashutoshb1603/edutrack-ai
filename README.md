# EduTrack AI — LMS with AI Evaluation & Tutoring

A portfolio-grade Learning Management System built with **FastAPI**, **MySQL**, and the **Anthropic API (claude-sonnet-4-6)**. Teachers create courses; students study and submit assignments; Claude auto-evaluates every submission and acts as a personal AI tutor.

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | FastAPI 0.111 + Uvicorn |
| ORM | SQLAlchemy 2.0 (DeclarativeBase) |
| Migrations | Alembic 1.13 |
| Database | MySQL 8+ via pymysql |
| AI | Anthropic API — claude-sonnet-4-6 |
| Auth | JWT (python-jose) + bcrypt (passlib) |
| Config | pydantic-settings (.env) |
| Frontend | Jinja2 templates + vanilla JS + custom CSS |

---

## Project Structure

```
edutrack-ai/
├── app/
│   ├── api/
│   │   ├── ai.py          # POST /ai/chat, /ai/chat/clear
│   │   ├── assignments.py # Assignment CRUD + submissions + feedback
│   │   ├── auth.py        # /auth/register, /auth/login, /auth/me
│   │   └── courses.py     # Course/lesson/progress routes
│   ├── models/
│   │   ├── user.py        # User + UserRole enum
│   │   ├── course.py      # Course
│   │   ├── enrollment.py  # Enrollment (unique constraint)
│   │   ├── lesson.py      # Lesson
│   │   ├── lesson_progress.py
│   │   ├── assignment.py
│   │   ├── submission.py
│   │   └── ai_feedback.py
│   ├── schemas/
│   │   ├── auth.py
│   │   ├── course.py
│   │   └── ai.py
│   ├── services/
│   │   ├── auth_service.py       # JWT + role guards
│   │   ├── course_service.py     # Course/lesson/progress CRUD
│   │   ├── assignment_service.py # Submit + AI eval
│   │   └── anthropic_service.py  # AI evaluation + chat
│   ├── static/
│   │   ├── css/style.css   # Dark design system
│   │   └── js/main.js      # Auth + api() helper
│   ├── templates/           # 12 Jinja2 HTML pages
│   ├── config.py
│   ├── database.py
│   └── main.py
├── alembic/
│   ├── versions/001_initial.py
│   ├── env.py
│   └── script.py.mako
├── alembic.ini
├── seed.py
├── requirements.txt
└── .env
```

---

## Setup — Step by Step

### 1. Prerequisites

- Python 3.10+
- MySQL 8.0+ running locally (or remote)
- An [Anthropic API key](https://console.anthropic.com/)

### 2. Clone / extract the project

```bash
cd /path/to/your/workspace
# if using git:
git clone <repo-url> edutrack-ai
cd edutrack-ai
```

### 3. Create the MySQL database

Log in to MySQL:

```bash
mysql -u root -p
```

Run:

```sql
CREATE DATABASE edutrack CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
EXIT;
```

### 4. Create a Python virtual environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure environment variables

```bash
cp .env.example .env
```

Edit `.env`:

```ini
DATABASE_URL=mysql+pymysql://root:YOUR_PASSWORD@localhost/edutrack
SECRET_KEY=change-this-to-a-long-random-string-32chars+
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440
ANTHROPIC_API_KEY=sk-ant-api03-...
APP_NAME=EduTrack AI
DEBUG=true
```

> **SECRET_KEY** — generate one: `python -c "import secrets; print(secrets.token_hex(32))"`

### 7. Run database migrations

```bash
alembic upgrade head
```

This creates all 8 tables: `users`, `courses`, `enrollments`, `lessons`, `lesson_progress`, `assignments`, `submissions`, `ai_feedback`.

### 8. Seed sample data (optional but recommended)

```bash
python seed.py
```

Creates:
- 2 teacher accounts + 2 student accounts
- 3 published courses (4 lessons each)
- 9 assignments (3 per course)
- Sample enrollments

**Login credentials:**

| Role | Email | Password |
|---|---|---|
| Teacher | arjun@edutrack.ai | teacher123 |
| Teacher | sneha@edutrack.ai | teacher123 |
| Student | ritik@edutrack.ai | student123 |
| Student | priya@edutrack.ai | student123 |

### 9. Start the server

```bash
uvicorn app.main:app --reload --port 8000
```

Open: [http://localhost:8000](http://localhost:8000)

---

## User Roles & Flows

### Teacher

1. Register at `/register` → select **Teacher** role
2. Login → redirected to **Teacher Dashboard**
3. Click **+ New Course** → fill title, description, category
4. Click **+ Lesson** on a course → add lesson title + content (markdown supported)
5. Click **+ Assignment** → write the instructions and max score
6. Click **Publish** to make the course visible to students

### Student

1. Register at `/register` → select **Student** role
2. Login → redirected to **Student Dashboard**
3. Visit **All Courses** → enroll in any published course
4. Visit **My Courses** → click a course to view lessons and mark them complete
5. Visit **Assignments** → find assignments for enrolled courses → click **Submit**
6. Write your answer in the textarea → submit
7. Claude automatically evaluates your submission (score 0–100 + written feedback)
8. Visit **AI Feedback** to see scores and feedback for all submissions
9. Visit **AI Tutor** to ask Claude anything about your courses

---

## API Reference

All endpoints require `Authorization: Bearer <token>` except `/auth/register` and `/auth/login`.

### Auth

| Method | Endpoint | Role | Description |
|---|---|---|---|
| POST | `/auth/register` | Public | Register new user |
| POST | `/auth/login` | Public | Login, returns JWT |
| GET | `/auth/me` | Any | Get current user info |

**Register body:**
```json
{
  "full_name": "Ritik Sharma",
  "email": "ritik@example.com",
  "password": "securepass",
  "role": "student"
}
```

**Login body:**
```json
{ "email": "ritik@example.com", "password": "securepass" }
```

**Login response:**
```json
{ "access_token": "eyJ...", "token_type": "bearer", "user": {...} }
```

---

### Courses

| Method | Endpoint | Role | Description |
|---|---|---|---|
| GET | `/courses/` | Any | List all published courses |
| POST | `/courses/` | Teacher | Create a course |
| GET | `/courses/my-courses` | Teacher | Teacher's own courses |
| GET | `/courses/my-enrollments` | Student | Student's enrolled courses |
| GET | `/courses/{id}` | Any | Get course detail |
| PATCH | `/courses/{id}` | Teacher | Update course (title, description, is_published) |
| POST | `/courses/{id}/enroll` | Student | Enroll in a course |
| POST | `/courses/{id}/lessons` | Teacher | Add lesson to course |
| GET | `/courses/{id}/lessons` | Any | List lessons in a course |
| POST | `/courses/{id}/lessons/{lid}/complete` | Student | Mark lesson complete |
| GET | `/courses/{id}/progress` | Student | Get progress % for course |

---

### Assignments

| Method | Endpoint | Role | Description |
|---|---|---|---|
| POST | `/assignments/course/{course_id}` | Teacher | Create assignment |
| GET | `/assignments/course/{course_id}` | Any | List assignments for a course |
| GET | `/assignments/{id}` | Any | Get single assignment |
| POST | `/assignments/{id}/submit` | Student | Submit answer (triggers AI eval) |
| GET | `/assignments/{id}/feedback` | Student | Get AI feedback for my submission |
| GET | `/assignments/my-submissions` | Student | All my submissions + feedback |

**Submit body:**
```json
{ "submission_text": "Here is my answer..." }
```

**Feedback response:**
```json
{
  "id": 1,
  "submission_id": 3,
  "score": 87,
  "feedback": "Good job! You correctly implemented...",
  "created_at": "2024-01-15T10:30:00"
}
```

---

### AI Tutor

| Method | Endpoint | Role | Description |
|---|---|---|---|
| POST | `/ai/chat` | Student | Send message to AI tutor |
| POST | `/ai/chat/clear` | Student | Clear chat history |

**Chat body:**
```json
{ "message": "Can you explain linear regression?" }
```

**Chat response:**
```json
{ "reply": "Sure! Linear regression is..." }
```

Chat history is stored in memory per user (last 20 messages). It resets on server restart.

---

## Pages (HTML)

| URL | Page | Role |
|---|---|---|
| `/` | Landing page | Public |
| `/login` | Login | Public |
| `/register` | Register | Public |
| `/courses` | All published courses | Any |
| `/course/{id}` | Course detail + lessons | Any |
| `/my-courses` | Enrolled courses + progress | Student |
| `/assignments` | Assignments for enrolled courses | Student |
| `/ai-feedback` | AI scores + feedback | Student |
| `/ai-tutor` | Chat with AI tutor | Student |
| `/student-dashboard` | Student stats overview | Student |
| `/teacher-dashboard` | Manage courses + content | Teacher |

---

## Key Design Decisions

**AI evaluation is non-blocking.** If the Anthropic API fails (network error, quota exceeded), the submission is still saved. Students see "Feedback pending" and can resubmit later.

**JWT stored in localStorage.** The `Auth` object in `main.js` handles token storage, injection into API calls, and 401 → redirect to login.

**Role enforcement is double-layered.** FastAPI `Depends()` guards at the API level + `Auth.redirectIfNotRole()` in JS at the page level.

**In-memory chat history.** Chat is per-user-id, capped at 20 messages, and resets on server restart. For persistence across restarts, store chat history in a database table.

**UniqueConstraints prevent duplicates.** `unique_enrollment` on (student_id, course_id) and `unique_lesson_progress` on (student_id, lesson_id) are enforced at the DB level.

---

## Development Commands

```bash
# Run server with auto-reload
uvicorn app.main:app --reload --port 8000

# Generate new migration after model changes
alembic revision --autogenerate -m "describe your change"

# Apply migrations
alembic upgrade head

# Downgrade one step
alembic downgrade -1

# View migration history
alembic history

# Seed sample data
python seed.py
```

---

## Environment Variables Reference

| Variable | Example | Description |
|---|---|---|
| `DATABASE_URL` | `mysql+pymysql://root:pass@localhost/edutrack` | MySQL connection string |
| `SECRET_KEY` | `abc123...` (32+ chars) | JWT signing secret |
| `ALGORITHM` | `HS256` | JWT algorithm |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `1440` | Token expiry (1440 = 1 day) |
| `ANTHROPIC_API_KEY` | `sk-ant-api03-...` | From console.anthropic.com |
| `APP_NAME` | `EduTrack AI` | Displayed in UI |
| `DEBUG` | `true` | FastAPI debug mode |

---

## Common Issues

**`ModuleNotFoundError: No module named 'app'`**  
Run `uvicorn` from the project root (the folder containing `app/`), not from inside `app/`.

**`Access denied for user 'root'@'localhost'`**  
Check your `DATABASE_URL` in `.env`. Password must match your MySQL root password.

**`ANTHROPIC_API_KEY not set`**  
Copy `.env.example` to `.env` and fill in the key. The server won't start without it if `DEBUG=false`.

**AI feedback shows "Feedback pending" indefinitely**  
Your Anthropic API key may be invalid or rate-limited. Check the server logs for the error.

**`alembic upgrade head` fails with "Table already exists"`**  
The database was already created by `Base.metadata.create_all`. Either drop all tables and re-migrate, or mark the migration as applied: `alembic stamp head`.

---

## License

MIT — use freely for learning and portfolio projects.
