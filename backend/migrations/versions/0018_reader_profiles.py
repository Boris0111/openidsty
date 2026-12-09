"""Record the validation profile of a release and its first concept activation."""
from alembic import op

revision = '0018'
down_revision = '0017'
branch_labels = None
depends_on = None
EXPAND_REVIEWED = 'Additive columns default old releases to legacy and preserve the old head before activation.'


def upgrade():
    op.execute("""ALTER TABLE research.research_releases
        ADD COLUMN reader_profile text NOT NULL DEFAULT 'legacy'
        CHECK (reader_profile IN ('legacy','concept-v1'))""")
    op.execute("""ALTER TABLE research.release_head
        ADD COLUMN first_concept_release_id uuid REFERENCES research.research_releases(release_id)""")


def downgrade():
    raise RuntimeError('Restoring the previous schema requires an isolated backup.')
