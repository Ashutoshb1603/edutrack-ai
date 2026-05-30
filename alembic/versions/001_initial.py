"""Initial schema — all tables

Revision ID: 001
Revises:
Create Date: 2024-01-01
"""
from alembic import op
import sqlalchemy as sa

revision = '001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        'users',
        sa.Column('id', sa.Integer, primary_key=True, index=True),
        sa.Column('full_name', sa.String(150), nullable=False),
        sa.Column('email', sa.String(200), unique=True, nullable=False, index=True),
        sa.Column('hashed_password', sa.String(255), nullable=False),
        sa.Column('role', sa.Enum('student', 'teacher', name='userrole'), nullable=False),
        sa.Column('created_at', sa.DateTime, server_default=sa.func.now()),
    )

    op.create_table(
        'courses',
        sa.Column('id', sa.Integer, primary_key=True, index=True),
        sa.Column('title', sa.String(200), nullable=False),
        sa.Column('description', sa.Text),
        sa.Column('category', sa.String(100)),
        sa.Column('is_published', sa.Boolean, server_default='0'),
        sa.Column('teacher_id', sa.Integer, sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False),
        sa.Column('created_at', sa.DateTime, server_default=sa.func.now()),
    )

    op.create_table(
        'enrollments',
        sa.Column('id', sa.Integer, primary_key=True, index=True),
        sa.Column('student_id', sa.Integer, sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False),
        sa.Column('course_id', sa.Integer, sa.ForeignKey('courses.id', ondelete='CASCADE'), nullable=False),
        sa.Column('enrolled_at', sa.DateTime, server_default=sa.func.now()),
        sa.UniqueConstraint('student_id', 'course_id', name='unique_enrollment'),
    )

    op.create_table(
        'lessons',
        sa.Column('id', sa.Integer, primary_key=True, index=True),
        sa.Column('course_id', sa.Integer, sa.ForeignKey('courses.id', ondelete='CASCADE'), nullable=False),
        sa.Column('title', sa.String(200), nullable=False),
        sa.Column('content', sa.Text),
        sa.Column('order', sa.Integer, server_default='0'),
        sa.Column('created_at', sa.DateTime, server_default=sa.func.now()),
    )

    op.create_table(
        'assignments',
        sa.Column('id', sa.Integer, primary_key=True, index=True),
        sa.Column('course_id', sa.Integer, sa.ForeignKey('courses.id', ondelete='CASCADE'), nullable=False),
        sa.Column('title', sa.String(200), nullable=False),
        sa.Column('description', sa.Text),
        sa.Column('due_date', sa.DateTime),
        sa.Column('max_score', sa.Integer, server_default='100'),
        sa.Column('created_at', sa.DateTime, server_default=sa.func.now()),
    )

    op.create_table(
        'submissions',
        sa.Column('id', sa.Integer, primary_key=True, index=True),
        sa.Column('assignment_id', sa.Integer, sa.ForeignKey('assignments.id', ondelete='CASCADE'), nullable=False),
        sa.Column('student_id', sa.Integer, sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False),
        sa.Column('submission_text', sa.Text, nullable=False),
        sa.Column('submitted_at', sa.DateTime, server_default=sa.func.now()),
    )

    op.create_table(
        'ai_feedback',
        sa.Column('id', sa.Integer, primary_key=True, index=True),
        sa.Column('submission_id', sa.Integer, sa.ForeignKey('submissions.id', ondelete='CASCADE'), unique=True, nullable=False),
        sa.Column('score', sa.Integer),
        sa.Column('feedback', sa.Text),
        sa.Column('created_at', sa.DateTime, server_default=sa.func.now()),
    )

    op.create_table(
        'lesson_progress',
        sa.Column('id', sa.Integer, primary_key=True, index=True),
        sa.Column('student_id', sa.Integer, sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False),
        sa.Column('lesson_id', sa.Integer, sa.ForeignKey('lessons.id', ondelete='CASCADE'), nullable=False),
        sa.Column('completed_at', sa.DateTime, server_default=sa.func.now()),
        sa.UniqueConstraint('student_id', 'lesson_id', name='unique_lesson_progress'),
    )


def downgrade() -> None:
    op.drop_table('lesson_progress')
    op.drop_table('ai_feedback')
    op.drop_table('submissions')
    op.drop_table('assignments')
    op.drop_table('lessons')
    op.drop_table('enrollments')
    op.drop_table('courses')
    op.drop_table('users')
