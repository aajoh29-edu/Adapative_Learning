"""Seed synthetic quest attempts for testing SuccessModel training."""
import random
from datetime import UTC, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import SessionLocal
from app.models import Base
from app.models.curriculum import Activity, Learner
from app.models.portal import ClassroomEnrollment
from app.models.progress import Attempt
from app.seeds.demo import seed_demo

MOCK_ATTEMPT_COUNT = 50


def _quest_activities(db: Session) -> list[Activity]:
    return [
        activity for activity in db.scalars(select(Activity).order_by(Activity.id))
        if activity.content.get("lessonId")
        and activity.content.get("publicationStatus") == "published"
        and {bool(option.get("isCorrect")) for option in activity.content.get("options", [])}
        == {True, False}
    ]


def seed_mock_attempts() -> None:
    with SessionLocal() as db:
        Base.metadata.create_all(bind=db.get_bind())
        enrolled = select(ClassroomEnrollment.learner_id).where(
            ClassroomEnrollment.learner_id == Learner.id
        ).exists()
        learners = list(db.scalars(
            select(Learner).where(Learner.parent_user_id.is_not(None) | enrolled)
            .order_by(Learner.id)
        ))
        if not learners:
            print("INFO: No parent-linked or classroom-enrolled learners found.")
            return

        activities = _quest_activities(db)
        if not activities:
            print("INFO: No published quest activities found. Loading the demo curriculum.")
            seed_demo(db)
            activities = _quest_activities(db)
        if not activities:
            raise RuntimeError("The demo seed did not provide any published quest activities.")

        rng = random.Random()
        base_time = datetime.now(UTC) - timedelta(days=5)
        for learner in learners:
            for index in range(MOCK_ATTEMPT_COUNT):
                activity = rng.choice(activities)
                options = activity.content["options"]
                correct = next(option for option in options if option.get("isCorrect"))
                wrong = next(option for option in options if not option.get("isCorrect"))
                selected = correct if rng.random() < 0.75 else wrong
                duration = rng.randint(5, 30)
                db.add(Attempt(
                    child_id=learner.id,
                    activity_id=activity.id,
                    skill_id=activity.primary_skill_id,
                    lesson_id=activity.content["lessonId"],
                    is_correct=selected["id"] == correct["id"],
                    answer={"selectedOptionId": selected["id"]},
                    selected_option_id=selected["id"],
                    correct_option_id=correct["id"],
                    active_duration_seconds=duration,
                    attempted_at=base_time + timedelta(hours=2 * index),
                ))
        db.commit()
        print(f"SUCCESS: Added {MOCK_ATTEMPT_COUNT} mock attempts each for {len(learners)} learners.")


if __name__ == "__main__":
    seed_mock_attempts()
