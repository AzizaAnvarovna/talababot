"""messages.via_menu: menyudan tanlangan savollar

Revision ID: d4e8a1c5f2b3
Revises: b5bcc4e07ed8
Create Date: 2026-12-03 16:00:00

Avvalgi menyu xabarlari ham belgilanadi: ular talaba xabari, ishonchi 1,0 va matni
bilimlar bazasidagi biror mavzu sarlavhasiga (birinchi savol namunasi) aynan teng.
Aniqlashtirish tugmasi xabari (matni = toifa nomi) menyu hisoblanmaydi.
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "d4e8a1c5f2b3"
down_revision: str | Sequence[str] | None = "b5bcc4e07ed8"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def _title(questions: str | None) -> str | None:
    return next((line.strip() for line in (questions or "").splitlines() if line.strip()), None)


def upgrade() -> None:
    with op.batch_alter_table("messages", schema=None) as batch_op:
        batch_op.add_column(
            sa.Column("via_menu", sa.Boolean(), nullable=False, server_default=sa.false())
        )

    conn = op.get_bind()
    titles = {
        title
        for title in (_title(q) for (q,) in conn.execute(sa.text("SELECT questions FROM kb_items")))
        if title
    }
    rows = conn.execute(
        sa.text(
            "SELECT id, text_masked, intent FROM messages "
            "WHERE sender = 'talaba' AND confidence = 1.0"
        )
    )
    ids = [row.id for row in rows if row.text_masked in titles and row.text_masked != row.intent]
    for message_id in ids:
        conn.execute(sa.text("UPDATE messages SET via_menu = 1 WHERE id = :id"), {"id": message_id})


def downgrade() -> None:
    with op.batch_alter_table("messages", schema=None) as batch_op:
        batch_op.drop_column("via_menu")
