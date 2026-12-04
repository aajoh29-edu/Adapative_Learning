"""Idempotently materialize the finite practice bank for the Activity foreign key."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.curriculum import Activity
from app.models.enums import ActivityType
from app.seeds.content_banks import LEVELS, PREFIX, quest_bank


def seed_varied_questions(session: Session, curriculum: dict, replays: list[dict]) -> dict[str, int]:
    existing = {
        row.id: row for row in session.scalars(select(Activity).where(Activity.id.startswith(PREFIX)))
    }
    inserted = 0
    total = 0
    for content in quest_bank(curriculum, replays):
        total += 1
        values = {
            "primary_skill_id": content["primarySkillId"],
            "type": ActivityType(content["type"].replace("-", "_")),
            "difficulty": LEVELS.index(content["difficulty"]) + 1,
            "content": content,
        }
        row = existing.pop(content["id"], None)
        if row is None:
            session.add(Activity(id=content["id"], **values))
            inserted += 1
        else:
            for key, value in values.items():
                setattr(row, key, value)
    for stale in existing.values():
        # Old attempts still reference these rows. Retire them from future quests only.
        stale.content = {**stale.content, "publicationStatus": "archived"}
    session.flush()
    return {"inserted": inserted, "skipped_already_present": total - inserted, "total": total}
