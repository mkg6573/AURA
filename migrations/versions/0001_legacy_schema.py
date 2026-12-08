"""Baseline the existing AURA tables and create any that are absent."""

from alembic import op
import sqlalchemy as sa

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    existing = set(sa.inspect(op.get_bind()).get_table_names())
    if 'reflections' not in existing:
        op.create_table('reflections',
            sa.Column('id', sa.Integer(), nullable=False),
            sa.Column('user_id', sa.Integer(), nullable=False),
            sa.Column('summary', sa.Text(), nullable=False),
            sa.Column('strengths', sa.Text(), nullable=True),
            sa.Column('weaknesses', sa.Text(), nullable=True),
            sa.Column('recommendation', sa.Text(), nullable=False),
            sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
            sa.PrimaryKeyConstraint('id')
        )
        op.create_index(op.f('ix_reflections_id'), 'reflections', ['id'], unique=False)
        op.create_index(op.f('ix_reflections_user_id'), 'reflections', ['user_id'], unique=False)

    if 'task_outcomes' not in existing:
        op.create_table('task_outcomes',
            sa.Column('id', sa.Integer(), nullable=False),
            sa.Column('user_id', sa.Integer(), nullable=False),
            sa.Column('task_id', sa.Integer(), nullable=False),
            sa.Column('result', sa.String(length=50), nullable=False),
            sa.Column('feedback', sa.Text(), nullable=True),
            sa.Column('reward', sa.Float(), nullable=True),
            sa.Column('completed_at', sa.DateTime(timezone=True), nullable=True),
            sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
            sa.PrimaryKeyConstraint('id'),
            sa.UniqueConstraint('user_id', 'task_id', name='uq_task_outcomes_user_task')
        )
        op.create_index(op.f('ix_task_outcomes_id'), 'task_outcomes', ['id'], unique=False)
        op.create_index(op.f('ix_task_outcomes_task_id'), 'task_outcomes', ['task_id'], unique=False)
        op.create_index(op.f('ix_task_outcomes_user_id'), 'task_outcomes', ['user_id'], unique=False)

    if 'users' not in existing:
        op.create_table('users',
            sa.Column('id', sa.Integer(), nullable=False),
            sa.Column('name', sa.String(length=100), nullable=False),
            sa.Column('email', sa.String(length=255), nullable=False),
            sa.Column('password_hash', sa.String(length=255), nullable=False),
            sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
            sa.PrimaryKeyConstraint('id')
        )
        op.create_index(op.f('ix_users_email'), 'users', ['email'], unique=True)
        op.create_index(op.f('ix_users_id'), 'users', ['id'], unique=False)

    if 'experiences' not in existing:
        op.create_table('experiences',
            sa.Column('id', sa.Integer(), nullable=False),
            sa.Column('user_id', sa.Integer(), nullable=False),
            sa.Column('task_id', sa.Integer(), nullable=False),
            sa.Column('outcome_id', sa.Integer(), nullable=True),
            sa.Column('state', sa.JSON(), nullable=False),
            sa.Column('action', sa.String(length=100), nullable=False),
            sa.Column('reward', sa.Float(), nullable=False),
            sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
            sa.ForeignKeyConstraint(['outcome_id'], ['task_outcomes.id'], ),
            sa.PrimaryKeyConstraint('id'),
            sa.UniqueConstraint('outcome_id', name='uq_experiences_outcome_id')
        )
        op.create_index(op.f('ix_experiences_id'), 'experiences', ['id'], unique=False)
        op.create_index(op.f('ix_experiences_outcome_id'), 'experiences', ['outcome_id'], unique=False)
        op.create_index(op.f('ix_experiences_task_id'), 'experiences', ['task_id'], unique=False)
        op.create_index(op.f('ix_experiences_user_id'), 'experiences', ['user_id'], unique=False)

    if 'google_calendar_connections' not in existing:
        op.create_table('google_calendar_connections',
            sa.Column('id', sa.Integer(), nullable=False),
            sa.Column('user_id', sa.Integer(), nullable=False),
            sa.Column('encrypted_credentials', sa.Text(), nullable=False),
            sa.Column('calendar_id', sa.String(length=255), nullable=False),
            sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
            sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
            sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
            sa.PrimaryKeyConstraint('id')
        )
        op.create_index(op.f('ix_google_calendar_connections_id'), 'google_calendar_connections', ['id'], unique=False)
        op.create_index(op.f('ix_google_calendar_connections_user_id'), 'google_calendar_connections', ['user_id'], unique=True)

    if 'tasks' not in existing:
        op.create_table('tasks',
            sa.Column('id', sa.Integer(), nullable=False),
            sa.Column('parent_task_id', sa.Integer(), nullable=True),
            sa.Column('user_id', sa.Integer(), nullable=False),
            sa.Column('title', sa.String(length=255), nullable=False),
            sa.Column('description', sa.Text(), nullable=True),
            sa.Column('status', sa.String(length=50), nullable=True),
            sa.Column('rl_action', sa.String(length=100), nullable=True),
            sa.Column('rl_state', sa.JSON(), nullable=True),
            sa.Column('priority', sa.String(length=50), nullable=True),
            sa.Column('difficulty', sa.String(length=20), nullable=True),
            sa.Column('available_time', sa.String(length=100), nullable=True),
            sa.Column('duration_minutes', sa.Integer(), nullable=True),
            sa.Column('deadline', sa.String(length=100), nullable=True),
            sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
            sa.Column('scheduled_at', sa.DateTime(timezone=True), nullable=True),
            sa.Column('completed_at', sa.DateTime(timezone=True), nullable=True),
            sa.PrimaryKeyConstraint('id')
        )
        op.create_index(op.f('ix_tasks_id'), 'tasks', ['id'], unique=False)
        op.create_index(op.f('ix_tasks_user_id'), 'tasks', ['user_id'], unique=False)


def downgrade():
    raise RuntimeError("Revision 0001 can adopt an existing database. Restore a backup to remove the baseline.")
