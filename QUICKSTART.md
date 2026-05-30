# EduTrack AI — Detailed Setup Guide

This guide walks through every single step to get EduTrack AI running from scratch, from zero to a working browser session. Aimed at someone setting up for the first time.

---

## What You Need Before Starting

| Requirement | Minimum Version | Check Command |
|---|---|---|
| Python | 3.10+ | `python --version` |
| pip | Any | `python -m pip --version` |
| MySQL **or** SQLite | MySQL 8+ (SQLite is built-in) | `mysql --version` |
| Anthropic API key | — | [console.anthropic.com](https://console.anthropic.com) |

> **No MySQL?** Use SQLite for local development. See Step 5b. Zero install required — Python includes it.

---

## Step 1 — Get the Project Files

If you received the project as a zip file:

```
Unzip the archive. You should have a folder called edutrack-ai/.
```

If cloning from git:

```bash
git clone <repo-url>
cd edutrack-ai
```

Open your terminal (Command Prompt, PowerShell, or Terminal) and navigate into the project folder:

```bash
cd path/to/edutrack-ai
# Example Windows: cd C:\Projects\edutrack-ai
# Example Mac/Linux: cd ~/projects/edutrack-ai
```

**Confirm you are in the right place.** You should see these files:

```
main.py is at: app/main.py
requirements is at: requirements.txt
env example is at: .env.example
```

---

## Step 2 — Create a Python Virtual Environment

A virtual environment keeps this project's packages isolated from other Python projects on your system.

**Windows (PowerShell or Command Prompt):**

```bash
python -m venv venv
```

**Mac / Linux:**

```bash
python3 -m venv venv
```

You will see a new folder called `venv/` appear in the project directory. This is normal.

---

## Step 3 — Activate the Virtual Environment

Every time you open a new terminal to work on this project, you must activate the venv first.

**Windows (PowerShell):**

```powershell
venv\Scripts\Activate.ps1
```

**Windows (Command Prompt):**

```cmd
venv\Scripts\activate.bat
```

**Mac / Linux:**

```bash
source venv/bin/activate
```

After activation, your terminal prompt will show `(venv)` at the start. This confirms it is active.

---

## Step 4 — Install Dependencies

With the venv active:

```bash
pip install -r requirements.txt
```

This installs: FastAPI, Uvicorn, SQLAlchemy, Alembic, PyMySQL, python-jose (JWT), passlib (bcrypt), Anthropic SDK, Jinja2, pydantic-settings.

It takes 1–3 minutes depending on your connection speed. You will see a list of packages being downloaded and installed. This is normal.

**If you see an error about `pip` not found:**

```bash
python -m pip install -r requirements.txt
```

---

## Step 5a — Set Up MySQL Database (if you have MySQL)

Log in to MySQL:

```bash
mysql -u root -p
# Enter your MySQL root password when prompted
```

Create the database:

```sql
CREATE DATABASE edutrack CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
EXIT;
```

Skip to Step 6.

---

## Step 5b — Use SQLite Instead (no MySQL needed)

SQLite is built into Python. No installation required. Perfect for local development and testing.

When you reach Step 6, use this DATABASE_URL instead of a MySQL one:

```
DATABASE_URL=sqlite:///./edutrack.db
```

SQLite will create a file called `edutrack.db` in the project folder automatically when the server starts.

**Important:** With SQLite, skip the `alembic upgrade head` step (Step 8). The server creates all tables automatically on first launch.

---

## Step 6 — Create the .env File

Copy the example file:

**Windows:**

```cmd
copy .env.example .env
```

**Mac / Linux:**

```bash
cp .env.example .env
```

Now open `.env` in any text editor (Notepad, VS Code, etc.) and fill in the values:

```ini
# For MySQL:
DATABASE_URL=mysql+pymysql://root:YOUR_MYSQL_PASSWORD@localhost/edutrack

# For SQLite (easier, no MySQL needed):
DATABASE_URL=sqlite:///./edutrack.db

# Generate a secret key — run this in your terminal:
# python -c "import secrets; print(secrets.token_hex(32))"
SECRET_KEY=paste-the-generated-key-here

ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440

# Get this from https://console.anthropic.com → API Keys
ANTHROPIC_API_KEY=sk-ant-api03-your-key-here

APP_NAME=EduTrack AI
DEBUG=true
```

**How to generate SECRET_KEY:**

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Copy the output and paste it as the `SECRET_KEY` value.

---

## Step 7 — Verify the .env is Correct

Before proceeding, double check:

- [ ] `DATABASE_URL` has the correct credentials (or is the SQLite string)
- [ ] `SECRET_KEY` is filled in (not the placeholder text)
- [ ] `ANTHROPIC_API_KEY` starts with `sk-ant-`

---

## Step 8 — Run Database Migrations (MySQL only)

**Skip this step if using SQLite.**

With the venv active and `.env` configured:

```bash
alembic upgrade head
```

You will see output like:

```
INFO  [alembic.runtime.migration] Running upgrade  -> 001, Initial schema
```

This creates all 8 tables in your MySQL database. Run this only once (or after each new migration file).

---

## Step 9 — Seed Sample Data (Recommended)

Creates test accounts, courses, lessons, and assignments so you can explore the app immediately:

```bash
python seed.py
```

Output will show:

```
Seed complete!

── Accounts created ──────────────────────────────────
Teachers:
  arjun@edutrack.ai  /  teacher123
  sneha@edutrack.ai  /  teacher123
Students:
  ritik@edutrack.ai  /  student123
  priya@edutrack.ai  /  student123

── Courses (3 published) ─────────────────────────────
  [1] Python for Beginners
  [2] Data Science with Pandas
  [3] Machine Learning Fundamentals
```

---

## Step 10 — Start the Server

```bash
uvicorn app.main:app --reload --port 8000
```

What each part means:
- `app.main:app` — the FastAPI app object inside `app/main.py`
- `--reload` — auto-restarts when you change code (development only)
- `--port 8000` — runs on port 8000

You will see:

```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Started reloader process [xxxxx]
INFO:     Started server process [xxxxx]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

**If the server starts without errors, the app is running.**

---

## Step 11 — Open in Browser

Visit: [http://localhost:8000](http://localhost:8000)

You will see the EduTrack AI landing page.

---

## Step 12 — Test as a Teacher

1. Click **Login** → use `arjun@edutrack.ai` / `teacher123`
2. You are redirected to **Teacher Dashboard**
3. Click **+ New Course** → create a test course
4. On your course card, click **+ Lesson** → add a lesson
5. Click **+ Assignment** → add an assignment with instructions
6. Click **Publish** → course goes live
7. Click **Logout** (bottom of sidebar)

---

## Step 13 — Test as a Student

1. Click **Login** → use `ritik@edutrack.ai` / `student123`
2. You are redirected to **Student Dashboard** — shows enrolled courses and submissions
3. Click **All Courses** in the sidebar → see published courses
4. Click **Enroll** on any course
5. Click **My Courses** → click the course → read lessons → click **Mark Done** on each
6. Click **Assignments** → find the assignment → click **Submit** → write an answer
7. Wait 5–10 seconds — Claude AI evaluates it automatically
8. Click **AI Feedback** → see your score (0–100) and written feedback
9. Click **AI Tutor** → ask Claude anything: *"Explain linear regression"*

---

## Step 14 — Test Registration (Optional)

1. Go to [http://localhost:8000/register](http://localhost:8000/register)
2. Create a new teacher account
3. Login with the new account — goes to Teacher Dashboard
4. Create a course, publish it
5. Logout → login with a student → enroll in that course

---

## Common Issues

### "Module not found" on startup

You forgot to activate the venv, or installed packages globally:

```bash
# Make sure venv is active (you see "(venv)" in your prompt)
# Then re-install:
pip install -r requirements.txt
```

### "Connection refused" or "Can't connect to MySQL"

Either:
- MySQL is not running — start it in your MySQL client or services panel
- The password in `DATABASE_URL` is wrong — check `.env`
- Use SQLite instead — change `DATABASE_URL=sqlite:///./edutrack.db`

### "ANTHROPIC_API_KEY" error

The key in `.env` is missing or wrong. Get a valid key from [console.anthropic.com](https://console.anthropic.com) → API Keys.

### Port 8000 already in use

```bash
# Use a different port:
uvicorn app.main:app --reload --port 8080
# Then visit: http://localhost:8080
```

### "ModuleNotFoundError: No module named 'app'"

You are running uvicorn from the wrong directory. Make sure you are inside the `edutrack-ai/` folder (the one that contains `app/`):

```bash
cd edutrack-ai   # must be in THIS folder
uvicorn app.main:app --reload --port 8000
```

### AI Feedback shows nothing

Claude evaluation runs asynchronously after submit. If it fails silently (API key invalid, network error), check the server terminal for error output. Submissions are always saved even if AI eval fails.

---

## Stopping the Server

Press `CTRL+C` in the terminal where uvicorn is running.

---

## Daily Development Workflow

Every time you come back to work on this project:

```bash
# 1. Navigate to project folder
cd path/to/edutrack-ai

# 2. Activate venv
venv\Scripts\Activate.ps1      # Windows PowerShell
# or
source venv/bin/activate        # Mac / Linux

# 3. Start the server
uvicorn app.main:app --reload --port 8000

# 4. Open browser → http://localhost:8000
```

---

## API Testing with curl (Optional)

Register a new user:
```bash
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"full_name":"Test User","email":"test@example.com","password":"pass123","role":"student"}'
```

Login:
```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"pass123"}'
```

The login response contains `access_token`. Use it as:
```bash
curl http://localhost:8000/auth/me \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

API docs (interactive, auto-generated by FastAPI):
- Swagger UI: [http://localhost:8000/docs](http://localhost:8000/docs)
- ReDoc: [http://localhost:8000/redoc](http://localhost:8000/redoc)
