"""Add editable About highlight cards to the profile.

Revision ID: 0002_profile_highlight_cards
Revises: 0001_initial_portfolio_schema
Create Date: 2026-12-19 18:00:00.000000
"""
from alembic import op
import sqlalchemy as sa


revision = '0002_profile_highlight_cards'
down_revision = '0001_initial_portfolio_schema'
branch_labels = None
depends_on = None


def upgrade():
    op.add_column(
        'profile',
        sa.Column('ai_ml_focus_title', sa.String(length=120), nullable=False, server_default='AI & ML Focus')
    )
    op.add_column(
        'profile',
        sa.Column(
            'ai_ml_focus_description',
            sa.String(length=2000),
            nullable=False,
            server_default='Convolutional models, predictive analytics & Grad-CAM.'
        )
    )
    op.add_column(
        'profile',
        sa.Column('backend_precision_title', sa.String(length=120), nullable=False, server_default='Backend Precision')
    )
    op.add_column(
        'profile',
        sa.Column(
            'backend_precision_description',
            sa.String(length=2000),
            nullable=False,
            server_default='REST APIs, MySQL relational schemas, and SQLAlchemy ORM.'
        )
    )


def downgrade():
    op.drop_column('profile', 'backend_precision_description')
    op.drop_column('profile', 'backend_precision_title')
    op.drop_column('profile', 'ai_ml_focus_description')
    op.drop_column('profile', 'ai_ml_focus_title')
