"""Add persistent goals, planning metadata, and task feedback."""

from alembic import op
import sqlalchemy as sa

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('goals',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('request_id', sa.Uuid()),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('title', sa.String(length=140), nullable=False),
        sa.Column('details', sa.Text(), nullable=False),
        sa.Column('deadline', sa.Date(), nullable=False),
        sa.Column('time_zone', sa.String(length=64), nullable=False),
        sa.Column('preferred_time', sa.Time(), nullable=False),
        sa.Column('session_minutes', sa.Integer(), nullable=False),
        sa.Column('domain', sa.String(length=40), nullable=False),
        sa.Column('difficulty', sa.String(length=20), nullable=False),
        sa.Column('plan_note', sa.Text(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('user_id', 'request_id', name='uq_goals_user_request')
    )
    op.create_index(op.f('ix_goals_user_id'), 'goals', ['user_id'], unique=False)
    op.add_column("tasks", sa.Column("goal_id", sa.Integer()))
    op.add_column("tasks", sa.Column("plan_order", sa.Integer()))
    op.add_column("tasks", sa.Column("calendar_event_id", sa.String(32)))
    op.create_index("ix_tasks_goal_id", "tasks", ["goal_id"])
    op.create_foreign_key("fk_tasks_goal_id", "tasks", "goals", ["goal_id"], ["id"])
    op.add_column("task_outcomes", sa.Column("actual_minutes", sa.Integer()))
    op.add_column("task_outcomes", sa.Column("session_feedback", sa.String(20)))
    op.add_column("task_outcomes", sa.Column("updated_at", sa.DateTime(timezone=True)))


def downgrade():
    op.drop_column("task_outcomes", "updated_at")
    op.drop_column("task_outcomes", "session_feedback")
    op.drop_column("task_outcomes", "actual_minutes")
    op.drop_constraint("fk_tasks_goal_id", "tasks", type_="foreignkey")
    op.drop_index("ix_tasks_goal_id", table_name="tasks")
    op.drop_column("tasks", "calendar_event_id")
    op.drop_column("tasks", "plan_order")
    op.drop_column("tasks", "goal_id")
    op.drop_table("goals")
