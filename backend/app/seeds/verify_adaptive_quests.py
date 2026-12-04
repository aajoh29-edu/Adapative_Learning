"""Run 15 generated questions for each of three synthetic learners in SQLite."""
from datetime import UTC, datetime, timedelta
from statistics import mean

from sqlalchemy import create_engine, event, select
from sqlalchemy.orm import Session

from app.ml.corpus import build_documents, sentences_of
from app.ml.model import fingerprint, train_model
from app.ml.tailor import predict_success, skill_state
from app.models import Base
from app.models.curriculum import Learner, ReadingText
from app.models.learning import LearningSession
from app.models.progress import Attempt
from app.models.voice import VoiceAttempt, WordResult
from app.seeds.content_banks import LEVELS, content_signature, practice_text
from app.seeds.demo import seed_demo
from app.seeds.verify_question_bank import audit
from app.services.curriculum import find_lesson
from app.services.question_generator import generate_quest

PROFILES = {"struggling": 3, "developing": 7, "proficient": 10}


def simulate() -> dict[str, float]:
    engine = create_engine("sqlite://")

    @event.listens_for(engine, "connect")
    def enable_foreign_keys(connection, _record) -> None:
        connection.execute("PRAGMA foreign_keys=ON")

    Base.metadata.create_all(engine)
    now = datetime(2026, 1, 1, tzinfo=UTC)
    lesson = find_lesson("lesson-letter-sounds-2")
    assert lesson is not None
    skill = lesson["activities"][0]["primarySkillId"]
    averages = {}
    with Session(engine) as db:
        seed_demo(db)
        audit_report = audit(db)
        assert not audit_report["invalidRows"]
        assert not audit_report["missingStandardLevels"]
        assert not audit_report["missingReadAloudLevels"]
        print(f'Bank: {audit_report["bankActivities"]} activities, '
              f'{audit_report["distinctQuestionSignatures"]} visible question signatures')
        model = train_model(db)
        original_corpus = fingerprint(build_documents(db))
        reading = next(text for text in db.scalars(select(ReadingText).order_by(ReadingText.id))
                       if "cat" in text.expected_words)
        for name, hits in PROFILES.items():
            learner = Learner(id=name, reading_level_id="level-1")
            db.add(learner)
            db.flush()
            voice = VoiceAttempt(
                child_id=name, activity_id=reading.activity_id, reading_text_id=reading.id,
                transcript="", word_confidences=[], accuracy=0, wcpm=0, duration_seconds=10,
                provider="web_speech", status="completed", created_at=now,
            )
            substituted = name == "developing"
            voice.word_results.append(WordResult(
                result_index=0, expected_word="cat",
                result_type="substitution" if substituted else "omission",
                actual_word="bat" if substituted else None,
            ))
            signatures, pairs, selected_levels, cat_prompts = set(), set(), [], set()
            predictions = []
            prior_pairs = set()
            history = []

            def record(activity: dict, is_correct: bool, time: datetime, session_id=None) -> None:
                attempt = Attempt(child_id=name, activity_id=activity["id"], skill_id=skill,
                                  is_correct=is_correct, answer={}, active_duration_seconds=5,
                                  attempted_at=time, session_id=session_id)
                db.add(attempt)
                history.append(attempt)

            def correct_at(index: int) -> bool:
                return index % 10 < hits

            for index in range(10):
                record(lesson["activities"][index % 5], correct_at(index),
                       now - timedelta(minutes=10 - index))
            db.flush()
            if name == "proficient":
                control = generate_quest(db, name, lesson, now=now, model=model)
                assert not any(item.get("followupOnly") for item in control)
            db.add(voice)
            db.flush()
            for quest in range(3):
                clock = now + timedelta(minutes=quest + 1)
                items = generate_quest(db, name, lesson, now=clock, model=model)
                assert items and len(items) == 5
                assert items == generate_quest(db, name, lesson, now=clock, model=model)
                quest_pairs = {(item["templateId"], item["practiceTarget"]) for item in items}
                assert not quest_pairs.intersection(prior_pairs)
                prior_pairs = quest_pairs
                session = LearningSession(learner_id=name, lesson_id=lesson["id"],
                                          total_activities=5, started_at=clock,
                                          practice_activities=items, is_completed=True)
                db.add(session)
                db.flush()
                state = skill_state(history, clock)
                for index, item in enumerate(items):
                    signatures.add(content_signature(item))
                    pairs.add((item["templateId"], item["practiceTarget"]))
                    tier = LEVELS.index(item["difficulty"]) + 1
                    selected_levels.append(tier)
                    difficulty = model.estimator.difficulty(sentences_of(practice_text(item)))
                    predictions.append(predict_success(model, state, tier / 3, difficulty))
                    if item["practiceTarget"] == "cat":
                        cat_prompts.add(item["prompt"])
                    record(item, correct_at(quest * 5 + index),
                           clock + timedelta(seconds=index), session.id)
                db.flush()
            averages[name] = mean(selected_levels)
            assert len(signatures) >= 14 and len(pairs) >= 14
            assert len(cat_prompts) >= 2
            print(f"{name:11} {len(signatures)}/15 unique questions, "
                  f"mean tier {averages[name]:.2f}, mean predicted success {mean(predictions):.2f}, "
                  f"cat practised in {len(cat_prompts)} prompts")
        assert fingerprint(build_documents(db)) == original_corpus
    assert averages["struggling"] < averages["developing"] < averages["proficient"]
    return averages


if __name__ == "__main__":
    simulate()
