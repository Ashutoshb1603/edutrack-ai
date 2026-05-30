"""
Seed script — creates all demo data for EduTrack AI.
Run from the project root: python seed.py

Accounts created:
  admin@admin.com   / Admin@123  → super_admin
  admint@admin.com  / Admin@123  → teacher
  admins@admin.com  / Admin@123  → student
  arjun@edutrack.ai / teacher123 → teacher
  sneha@edutrack.ai / teacher123 → teacher
  ritik@edutrack.ai / student123 → student
  priya@edutrack.ai / student123 → student
  amit@edutrack.ai  / student123 → student
"""
import sys
import logging
from pathlib import Path
from datetime import datetime, timezone, timedelta

logging.disable(logging.WARNING)  # silence SQLAlchemy SQL echo

# ── Wipe existing DB so create_all starts clean ─────────────────────────────
DB_PATH = Path("edutrack.db")
if DB_PATH.exists():
    DB_PATH.unlink()
    print("  removed old edutrack.db")

# ── Bootstrap app (must happen before any model imports) ────────────────────
from app.database import engine, Base, SessionLocal
import app.models  # registers all ORM models
Base.metadata.create_all(bind=engine)
print("  schema created")

from app.models.user import User, UserRole
from app.models.course import Course
from app.models.lesson import Lesson
from app.models.assignment import Assignment
from app.models.enrollment import Enrollment
from app.models.lesson_progress import LessonProgress
from app.models.submission import Submission
from app.models.ai_feedback import AIFeedback
from app.services.auth_service import hash_password


def now():
    return datetime.now(timezone.utc)


def past(days=0, hours=0):
    return now() - timedelta(days=days, hours=hours)


db = SessionLocal()

# ── 1. USERS ─────────────────────────────────────────────────────────────────
print("  seeding users…")

users_data = [
    # email,                  full_name,             password,     role
    ("admin@admin.com",      "Admin Super",          "Admin@123",  UserRole.super_admin),
    ("admint@admin.com",     "Admin Teacher",        "Admin@123",  UserRole.teacher),
    ("admins@admin.com",     "Admin Student",        "Admin@123",  UserRole.student),
    ("arjun@edutrack.ai",    "Dr. Arjun Mehta",     "teacher123", UserRole.teacher),
    ("sneha@edutrack.ai",    "Prof. Sneha Kapoor",  "teacher123", UserRole.teacher),
    ("ritik@edutrack.ai",    "Ritik Sharma",         "student123", UserRole.student),
    ("priya@edutrack.ai",    "Priya Patel",          "student123", UserRole.student),
    ("amit@edutrack.ai",     "Amit Verma",           "student123", UserRole.student),
]

user_map = {}
for email, full_name, password, role in users_data:
    u = User(
        full_name=full_name,
        email=email,
        password_hash=hash_password(password),
        role=role,
        created_at=past(days=30),
    )
    db.add(u)
    db.flush()
    user_map[email] = u

db.commit()

# Aliases for convenience
arjun   = user_map["arjun@edutrack.ai"]
sneha   = user_map["sneha@edutrack.ai"]
admint  = user_map["admint@admin.com"]
admins  = user_map["admins@admin.com"]
ritik   = user_map["ritik@edutrack.ai"]
priya   = user_map["priya@edutrack.ai"]
amit    = user_map["amit@edutrack.ai"]

# ── 2. COURSES ────────────────────────────────────────────────────────────────
print("  seeding courses…")

courses_data = [
    # title,                          description,                                    category,       teacher,  days_ago
    (
        "Python for Beginners",
        "A complete introduction to Python programming. Learn variables, loops, functions, and file handling from scratch.",
        "Programming",
        arjun,
        25,
    ),
    (
        "Data Science with Pandas",
        "Master data manipulation and analysis using Pandas, NumPy, and Matplotlib. Real-world datasets included.",
        "Data Science",
        arjun,
        20,
    ),
    (
        "Machine Learning Fundamentals",
        "Understand supervised and unsupervised learning. Build regression, classification, and clustering models.",
        "AI/ML",
        sneha,
        18,
    ),
    (
        "Web Development Bootcamp",
        "Build modern web apps with HTML, CSS, JavaScript, and React. Deploy your first app by the end of the course.",
        "Web Development",
        admint,
        15,
    ),
    (
        "Statistics for Data Science",
        "Probability, distributions, hypothesis testing, and Bayesian reasoning — all you need for data-driven decisions.",
        "Mathematics",
        sneha,
        12,
    ),
]

course_map = {}
for title, description, category, teacher, days_ago in courses_data:
    c = Course(
        title=title,
        description=description,
        category=category,
        is_published=True,
        teacher_id=teacher.id,
        created_at=past(days=days_ago),
    )
    db.add(c)
    db.flush()
    course_map[title] = c

db.commit()

python_course  = course_map["Python for Beginners"]
ds_course      = course_map["Data Science with Pandas"]
ml_course      = course_map["Machine Learning Fundamentals"]
web_course     = course_map["Web Development Bootcamp"]
stats_course   = course_map["Statistics for Data Science"]

# ── 3. LESSONS ────────────────────────────────────────────────────────────────
print("  seeding lessons…")

lessons_data = {
    python_course.id: [
        ("Introduction to Python",
         "## What is Python?\nPython is a high-level, general-purpose programming language known for its clean syntax and readability.\n\n## Installing Python\nDownload from python.org. Verify with `python --version`.\n\n## Your First Program\n```python\nprint('Hello, World!')\n```\n\nPython uses indentation instead of braces. Every block must be consistently indented."),
        ("Variables and Data Types",
         "## Variables\nVariables store data values. Python is dynamically typed.\n\n```python\nname = 'Alice'\nage = 25\nheight = 5.7\nis_student = True\n```\n\n## Core Types\n- `str` — text\n- `int` — whole numbers\n- `float` — decimals\n- `bool` — True/False\n- `list` — ordered collection\n- `dict` — key-value pairs"),
        ("Control Flow — if, for, while",
         "## Conditionals\n```python\nif score >= 90:\n    print('A')\nelif score >= 80:\n    print('B')\nelse:\n    print('C')\n```\n\n## Loops\n```python\nfor i in range(5):\n    print(i)\n\nwhile count < 10:\n    count += 1\n```\n\nUse `break` to exit early and `continue` to skip an iteration."),
        ("Functions and Scope",
         "## Defining Functions\n```python\ndef greet(name, greeting='Hello'):\n    return f'{greeting}, {name}!'\n\nprint(greet('Ritik'))          # Hello, Ritik!\nprint(greet('Priya', 'Hi'))   # Hi, Priya!\n```\n\n## Scope\nVariables defined inside a function are local. Use `global` keyword to modify module-level variables (avoid when possible)."),
        ("File Handling and Exceptions",
         "## Reading Files\n```python\nwith open('data.txt', 'r') as f:\n    content = f.read()\n```\n\n## Writing Files\n```python\nwith open('output.txt', 'w') as f:\n    f.write('Hello!')\n```\n\n## Exceptions\n```python\ntry:\n    result = 10 / 0\nexcept ZeroDivisionError as e:\n    print(f'Error: {e}')\nfinally:\n    print('Done')\n```"),
    ],
    ds_course.id: [
        ("Introduction to Pandas",
         "## What is Pandas?\nPandas is the go-to library for data manipulation in Python.\n\n```python\nimport pandas as pd\n\ndf = pd.read_csv('data.csv')\nprint(df.head())\nprint(df.shape)     # rows, columns\nprint(df.dtypes)    # column types\n```\n\nThe core data structures are `Series` (1D) and `DataFrame` (2D table)."),
        ("Data Cleaning",
         "## Handling Missing Values\n```python\ndf.isnull().sum()          # count nulls per column\ndf.dropna()                # drop rows with any null\ndf.fillna(0)               # fill nulls with 0\ndf['age'].fillna(df['age'].mean())  # fill with mean\n```\n\n## Duplicates\n```python\ndf.duplicated().sum()\ndf.drop_duplicates(inplace=True)\n```"),
        ("Data Aggregation and GroupBy",
         "## GroupBy\n```python\ndf.groupby('department')['salary'].mean()\ndf.groupby('city').agg({'sales': 'sum', 'orders': 'count'})\n```\n\n## Pivot Tables\n```python\npd.pivot_table(df, values='revenue', index='quarter', columns='region', aggfunc='sum')\n```\n\n## Apply\n```python\ndf['salary_k'] = df['salary'].apply(lambda x: x / 1000)\n```"),
        ("Data Visualization with Matplotlib",
         "## Basic Plots\n```python\nimport matplotlib.pyplot as plt\n\nplt.plot(df['month'], df['sales'])\nplt.bar(categories, values)\nplt.scatter(df['age'], df['income'])\nplt.hist(df['score'], bins=20)\n```\n\n## Customization\n```python\nplt.title('Monthly Sales')\nplt.xlabel('Month')\nplt.ylabel('Sales')\nplt.legend()\nplt.tight_layout()\nplt.savefig('chart.png')\n```"),
        ("Merging and Joining DataFrames",
         "## Merge\n```python\nresult = pd.merge(df1, df2, on='customer_id', how='inner')\nresult = pd.merge(df1, df2, on='id', how='left')\n```\n\n## Concat\n```python\ncombined = pd.concat([df1, df2], ignore_index=True)\n```\n\n## Join Types\n- `inner` — only matching rows\n- `left` — all from left, matched from right\n- `outer` — all rows from both"),
    ],
    ml_course.id: [
        ("Introduction to Machine Learning",
         "## What is ML?\nMachine learning enables systems to learn patterns from data without being explicitly programmed for each task.\n\n## Types\n- **Supervised** — labelled data (regression, classification)\n- **Unsupervised** — no labels (clustering, dimensionality reduction)\n- **Reinforcement** — learning via reward signals\n\n## The ML Workflow\n1. Collect data → 2. Preprocess → 3. Train → 4. Evaluate → 5. Deploy"),
        ("Linear Regression",
         "## Concept\nLinear regression models the relationship between a continuous target and one or more features.\n\n```python\nfrom sklearn.linear_model import LinearRegression\nfrom sklearn.model_selection import train_test_split\n\nX_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2)\nmodel = LinearRegression()\nmodel.fit(X_train, y_train)\npred = model.predict(X_test)\n```\n\n## Evaluation\n- MAE, MSE, RMSE, R²"),
        ("Classification with Decision Trees",
         "## Decision Tree\n```python\nfrom sklearn.tree import DecisionTreeClassifier\n\nclf = DecisionTreeClassifier(max_depth=5, random_state=42)\nclf.fit(X_train, y_train)\nprint(clf.score(X_test, y_test))\n```\n\n## Key Concepts\n- **Gini impurity** — measures node purity\n- **max_depth** — controls overfitting\n- **feature_importances_** — which features matter most\n\nRandom Forests (ensemble of trees) usually outperform a single tree."),
        ("Model Evaluation and Cross-Validation",
         "## Train/Test Split\nAlways evaluate on data the model has never seen.\n\n## Cross-Validation\n```python\nfrom sklearn.model_selection import cross_val_score\n\nscores = cross_val_score(model, X, y, cv=5, scoring='accuracy')\nprint(scores.mean(), scores.std())\n```\n\n## Metrics\n- **Accuracy** — correct / total\n- **Precision** — TP / (TP + FP)\n- **Recall** — TP / (TP + FN)\n- **F1** — harmonic mean of precision and recall\n- **ROC-AUC** — area under the curve"),
        ("Unsupervised Learning — K-Means Clustering",
         "## K-Means\n```python\nfrom sklearn.cluster import KMeans\n\nkmeans = KMeans(n_clusters=3, random_state=42)\nkmeans.fit(X)\nlabels = kmeans.labels_\ncenters = kmeans.cluster_centers_\n```\n\n## Choosing K\nUse the **elbow method** — plot inertia vs. K and look for the bend.\n\n```python\ninertias = [KMeans(n_clusters=k).fit(X).inertia_ for k in range(2, 11)]\nplt.plot(range(2, 11), inertias)\n```"),
    ],
    web_course.id: [
        ("HTML Fundamentals",
         "## HTML Structure\n```html\n<!DOCTYPE html>\n<html lang='en'>\n<head>\n  <meta charset='UTF-8'>\n  <title>My Page</title>\n</head>\n<body>\n  <h1>Hello World</h1>\n  <p>This is a paragraph.</p>\n</body>\n</html>\n```\n\n## Semantic Elements\nUse meaningful tags: `<header>`, `<nav>`, `<main>`, `<section>`, `<article>`, `<footer>`. Screen readers and search engines rely on them."),
        ("CSS Styling and Layout",
         "## Selectors\n```css\nh1 { color: #111; }\n.card { border-radius: 8px; }\n#hero { padding: 4rem; }\n```\n\n## Box Model\nEvery element has: content → padding → border → margin.\n\n## Flexbox\n```css\n.container {\n  display: flex;\n  justify-content: space-between;\n  align-items: center;\n  gap: 1rem;\n}\n```\n\n## Grid\n```css\n.grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 1rem; }\n```"),
        ("JavaScript Essentials",
         "## Variables and Functions\n```js\nconst name = 'Ritik';\nlet count = 0;\n\nfunction greet(n) {\n  return `Hello, ${n}!`;\n}\n\nconst add = (a, b) => a + b;\n```\n\n## DOM Manipulation\n```js\nconst btn = document.getElementById('submit');\nbtn.addEventListener('click', () => {\n  document.querySelector('.result').textContent = 'Clicked!';\n});\n```"),
        ("Async JavaScript and Fetch API",
         "## Promises\n```js\nfetch('/api/users')\n  .then(res => res.json())\n  .then(data => console.log(data))\n  .catch(err => console.error(err));\n```\n\n## Async/Await\n```js\nasync function loadUser(id) {\n  try {\n    const res = await fetch(`/api/users/${id}`);\n    if (!res.ok) throw new Error('Not found');\n    return await res.json();\n  } catch (err) {\n    console.error(err);\n  }\n}\n```"),
        ("Introduction to React",
         "## Components\n```jsx\nfunction Card({ title, body }) {\n  return (\n    <div className='card'>\n      <h2>{title}</h2>\n      <p>{body}</p>\n    </div>\n  );\n}\n```\n\n## State and Effects\n```jsx\nimport { useState, useEffect } from 'react';\n\nfunction Counter() {\n  const [count, setCount] = useState(0);\n  useEffect(() => { document.title = `Count: ${count}`; }, [count]);\n  return <button onClick={() => setCount(c => c + 1)}>{count}</button>;\n}\n```"),
    ],
    stats_course.id: [
        ("Probability Basics",
         "## What is Probability?\nProbability measures how likely an event is. It ranges from 0 (impossible) to 1 (certain).\n\n## Key Rules\n- **Addition rule:** P(A or B) = P(A) + P(B) – P(A and B)\n- **Multiplication rule:** P(A and B) = P(A) × P(B|A)\n- **Complement:** P(not A) = 1 – P(A)\n\n## Conditional Probability\nP(B|A) = P(A and B) / P(A)\n\nBayes' theorem: P(A|B) = P(B|A) × P(A) / P(B)"),
        ("Descriptive Statistics",
         "## Central Tendency\n- **Mean** — sum / count (sensitive to outliers)\n- **Median** — middle value (robust to outliers)\n- **Mode** — most frequent value\n\n## Spread\n- **Variance** — average squared deviation from mean\n- **Standard deviation** — square root of variance\n- **IQR** — Q3 minus Q1 (robust spread measure)\n\n## In Python\n```python\nimport numpy as np\nnp.mean(data); np.median(data); np.std(data)\n```"),
        ("Probability Distributions",
         "## Discrete Distributions\n- **Binomial** — n trials, probability p of success each\n- **Poisson** — events per interval given rate λ\n\n## Continuous Distributions\n- **Uniform** — equal probability across range\n- **Normal (Gaussian)** — bell curve, defined by μ and σ\n- **Exponential** — time between events\n\n```python\nfrom scipy import stats\nstats.norm.pdf(x, loc=0, scale=1)  # standard normal\nstats.binom.pmf(k, n, p)           # binomial pmf\n```"),
        ("Hypothesis Testing",
         "## Null vs Alternative Hypothesis\n- H₀ (null) — no effect, default assumption\n- H₁ (alternative) — the effect we're testing for\n\n## p-value\nProbability of observing results as extreme as the data, assuming H₀ is true.\n\n## Common Tests\n- **t-test** — compare means of two groups\n- **chi-squared** — test independence between categories\n- **ANOVA** — compare means across 3+ groups\n\n```python\nfrom scipy import stats\nt_stat, p_value = stats.ttest_ind(group_a, group_b)\n```"),
        ("Correlation and Linear Regression",
         "## Correlation\nPearson r measures linear association (–1 to +1).\n\n```python\nnp.corrcoef(x, y)           # correlation matrix\nstats.pearsonr(x, y)        # r and p-value\n```\n\n## Simple Linear Regression\ny = β₀ + β₁x + ε\n\n- β₁ (slope) = Cov(X,Y) / Var(X)\n- β₀ (intercept) = ȳ – β₁x̄\n- R² tells you how much variance in Y is explained by X\n\n```python\nfrom sklearn.linear_model import LinearRegression\nmodel = LinearRegression().fit(X.reshape(-1,1), y)\n```"),
    ],
}

lesson_map = {}  # course_id → [list of Lesson objects]
for course_id, lesson_list in lessons_data.items():
    lesson_map[course_id] = []
    for order, (title, content) in enumerate(lesson_list, start=1):
        lesson = Lesson(
            course_id=course_id,
            title=title,
            content=content,
            order=order,
            created_at=past(days=20 - order),
        )
        db.add(lesson)
        db.flush()
        lesson_map[course_id].append(lesson)

db.commit()

# ── 4. ASSIGNMENTS ────────────────────────────────────────────────────────────
print("  seeding assignments…")

assignments_data = {
    python_course.id: [
        ("Hello World Program",
         "Write a Python program that asks the user for their name and age, then prints a personalised greeting. Include basic input validation to ensure the age is a positive integer.",
         100),
        ("FizzBuzz Challenge",
         "Write a Python function `fizzbuzz(n)` that prints numbers from 1 to n. For multiples of 3 print 'Fizz', for multiples of 5 print 'Buzz', for multiples of both print 'FizzBuzz'.",
         100),
        ("File Word Counter",
         "Write a Python script that reads a text file, counts the frequency of each word (case-insensitive), and prints the top 10 most common words with their counts.",
         100),
    ],
    ds_course.id: [
        ("Titanic Dataset Analysis",
         "Load the Titanic dataset using Pandas. Clean the data (handle nulls, drop irrelevant columns), compute survival rates by gender and passenger class, and produce two visualizations.",
         100),
        ("Sales Data Aggregation",
         "Given a sales CSV with columns [date, region, product, revenue, units], use GroupBy to compute: (1) monthly revenue by region, (2) top 5 products by total revenue, (3) average order size.",
         100),
        ("Data Cleaning Challenge",
         "You are given a messy dataset. Identify and fix: duplicate rows, inconsistent category values, outliers in numerical columns, and missing values. Document each decision.",
         100),
    ],
    ml_course.id: [
        ("House Price Prediction",
         "Build a linear regression model to predict house prices using the provided dataset. Split 80/20 train/test. Report MAE, RMSE, and R². Interpret the top 3 most impactful features.",
         100),
        ("Iris Classification",
         "Train a Decision Tree classifier on the Iris dataset. Tune max_depth using 5-fold cross-validation. Produce a classification report showing precision, recall, and F1 per class.",
         100),
        ("Customer Segmentation",
         "Apply K-Means clustering to the provided customer dataset (age, annual income, spending score). Use the elbow method to choose K. Label and interpret each cluster.",
         100),
    ],
    web_course.id: [
        ("Personal Portfolio Page",
         "Build a single-page HTML/CSS portfolio that includes: a navigation bar, hero section with your name and role, a skills section with at least 6 items, and a contact form. Must be responsive.",
         100),
        ("Todo App in Vanilla JS",
         "Build a Todo app using HTML, CSS, and vanilla JavaScript. Features required: add tasks, mark complete, delete tasks, filter by status. Persist data using localStorage.",
         100),
        ("React Weather Dashboard",
         "Build a React component that fetches and displays weather data. Show temperature, humidity, and a 5-day forecast. Use useState for data and useEffect for the API call.",
         100),
    ],
    stats_course.id: [
        ("Probability Problem Set",
         "Solve 5 probability problems covering: conditional probability, Bayes' theorem, binomial distribution, and Poisson events. Show full working for each solution.",
         100),
        ("Hypothesis Testing Report",
         "Given a dataset of exam scores for two classes, conduct a two-sample t-test at α=0.05. State hypotheses, compute the test statistic, interpret the p-value, and write a conclusion.",
         100),
        ("Correlation Analysis",
         "Using the provided housing dataset, compute the Pearson correlation matrix for all numerical columns. Visualise with a heatmap. Identify 3 pairs with strong correlations and explain why.",
         100),
    ],
}

assignment_map = {}  # course_id → [list of Assignment objects]
for course_id, assign_list in assignments_data.items():
    assignment_map[course_id] = []
    for idx, (title, description, max_score) in enumerate(assign_list):
        a = Assignment(
            course_id=course_id,
            title=title,
            description=description,
            max_score=max_score,
            created_at=past(days=15 - idx * 2),
        )
        db.add(a)
        db.flush()
        assignment_map[course_id].append(a)

db.commit()

# ── 5. ENROLLMENTS ────────────────────────────────────────────────────────────
print("  seeding enrollments…")

enrollment_plan = [
    # (student, [courses])
    (admins, [python_course, web_course, ml_course]),
    (ritik,  [python_course, ds_course]),
    (priya,  [python_course, ml_course]),
    (amit,   [ds_course, stats_course]),
]

enrollment_map = {}  # (student_id, course_id) → Enrollment
for student, courses in enrollment_plan:
    for course in courses:
        e = Enrollment(
            student_id=student.id,
            course_id=course.id,
            enrolled_at=past(days=10),
        )
        db.add(e)
        db.flush()
        enrollment_map[(student.id, course.id)] = e

db.commit()

# ── 6. LESSON PROGRESS ────────────────────────────────────────────────────────
print("  seeding lesson progress…")

for student, courses in enrollment_plan:
    for course in courses:
        lessons = lesson_map[course.id]
        for lesson in lessons[:3]:  # mark first 3 of 5 as complete (~60%)
            lp = LessonProgress(
                student_id=student.id,
                lesson_id=lesson.id,
                completed=True,
                completed_at=past(days=7),
            )
            db.add(lp)

db.commit()

# ── 7. SUBMISSIONS + AI FEEDBACK ─────────────────────────────────────────────
print("  seeding submissions and AI feedback…")

# Realistic submission texts per assignment index (0, 1, 2)
submission_texts = {
    0: (
        "I wrote a program that uses the input() function to ask for name and age. "
        "The program checks if the age is a positive integer by wrapping the int() conversion "
        "in a try-except block and re-prompts the user if the input is invalid. "
        "The greeting message uses an f-string for clean formatting."
    ),
    1: (
        "I implemented the fizzbuzz function using a for loop from 1 to n+1. "
        "Inside the loop I check divisibility by 15 first (both 3 and 5), then by 3, then by 5, "
        "and finally print the number itself. I also wrote a brief unit test using assert statements."
    ),
    2: (
        "My script opens the file using a with statement, reads it line by line, splits on whitespace, "
        "and converts each word to lowercase before inserting it into a Counter dictionary. "
        "I then use Counter.most_common(10) to get the top 10 words and print them in a formatted table."
    ),
}

feedback_texts = {
    0: (
        "Good use of exception handling for input validation. The f-string greeting is clean and readable. "
        "Consider using a while loop to keep prompting until valid input is received, rather than exiting on error."
    ),
    1: (
        "Correct implementation with proper divisibility order (15 before 3 and 5). "
        "The unit tests are a nice addition. You could extend the solution with edge-case tests for n=0 and negative n."
    ),
    2: (
        "Solid approach using Counter. The with statement for file handling is best practice. "
        "For extra points, consider normalising punctuation (strip commas, periods) before counting."
    ),
}

# Scores per student (different performance levels)
score_profiles = {
    admins.id:  [88, 75, 92],
    ritik.id:   [95, 82, 78],
    priya.id:   [70, 85, 68],
    amit.id:    [80, 73, 91],
}

for student, courses in enrollment_plan:
    scores = score_profiles.get(student.id, [80, 80, 80])
    for course in courses:
        assignments = assignment_map[course.id]
        for assign_idx in range(min(2, len(assignments))):  # 2 submissions per course
            assignment = assignments[assign_idx]
            sub_text = submission_texts.get(assign_idx, "I completed this assignment as instructed.")
            sub = Submission(
                assignment_id=assignment.id,
                student_id=student.id,
                submission_text=sub_text,
                submitted_at=past(days=5, hours=assign_idx * 6),
            )
            db.add(sub)
            db.flush()

            score = float(scores[assign_idx % len(scores)])
            fb_text = feedback_texts.get(assign_idx,
                "Good work overall. Review the areas indicated and try to push for more depth in your explanations.")
            fb = AIFeedback(
                submission_id=sub.id,
                score=score,
                feedback=fb_text,
                created_at=past(days=4, hours=assign_idx * 6),
            )
            db.add(fb)

db.commit()
db.close()

# ── Summary ───────────────────────────────────────────────────────────────────
print()
print("✓ Seed complete!")
print()
print("  Accounts:")
print("    admin@admin.com   / Admin@123  → super_admin")
print("    admint@admin.com  / Admin@123  → teacher     (Web Dev Bootcamp)")
print("    admins@admin.com  / Admin@123  → student     (3 courses, progress + submissions)")
print("    arjun@edutrack.ai / teacher123 → teacher     (Python, Data Science)")
print("    sneha@edutrack.ai / teacher123 → teacher     (ML Fundamentals, Statistics)")
print("    ritik@edutrack.ai / student123 → student")
print("    priya@edutrack.ai / student123 → student")
print("    amit@edutrack.ai  / student123 → student")
print()
print("  Data: 5 courses · 25 lessons · 15 assignments · ~16 submissions · ~16 AI feedback rows")
