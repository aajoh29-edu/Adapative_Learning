"""Assemble deterministic quests from a seeded, curriculum-only activity bank."""
from collections import defaultdict
from datetime import UTC, datetime
from random import Random

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.ml.corpus import sentences_of
from app.ml.model import ReadQuestModel, current_model
from app.ml.tailor import TARGET_SUCCESS, missed_words, predict_success, skill_state
from app.models.curriculum import Activity
from app.models.learning import LearningSession
from app.models.progress import Attempt
from app.seeds.content_banks import PREFIX, content_signature, practice_text
from app.utils.tokenizer import tokenize_text

BAND_LEVEL = {"needs_focus": 1, "developing": 2, "proficient": 3, "mastered": 3, "unknown": 2}


def _pair(activity: dict) -> tuple:
    return activity.get("templateId"), activity.get("practiceTarget")


def assemble_quest(
    candidates: list[Activity], slots: list[dict], model: ReadQuestModel,
    states: dict, errors: set[str], previous: list[list[dict]], recent_ids: set[str],
) -> list[dict]:
    """Choose a unique visible question per slot, relaxing older history first."""
    previous_items = [item for quest in previous for item in quest]
    seen_prompts = {content_signature(item) for item in previous_items}
    seen_pairs = {_pair(item) for item in previous_items}
    last_prompts = {content_signature(item) for item in previous[0]} if previous else set()
    last_pairs = {_pair(item) for item in previous[0]} if previous else set()
    missed_patterns = {
        (row.primary_skill_id, row.content["practicePattern"])
        for row in candidates
        if row.content.get("practicePattern") and row.content["practiceTarget"] in errors
    }
    last_types = {(item.get("practiceTarget"), item["type"]) for item in previous[0]} if previous else set()
    ranked = defaultdict(list)
    for row in candidates:
        content = row.content
        state = states[row.primary_skill_id]
        target = content["practiceTarget"]
        level = row.difficulty
        sentences = sentences_of(practice_text(content))
        difficulty = model.estimator.difficulty(sentences)
        predicted = predict_success(model, state, level / 3, difficulty)
        exact = target.casefold() in errors or any(errors.intersection(tokens) for tokens in sentences)
        pattern = (row.primary_skill_id, content.get("practicePattern")) in missed_patterns
        if content.get("followupOnly") and not (exact or pattern):
            continue
        alternate = (content.get("followupOnly") and target in errors
                     and (target, content["type"]) not in last_types)
        complexity = (min(1.0, max(0, len(target) - 3) / 4)
                      if len(tokenize_text(target)) == 1 else 0.5)
        rank = (abs(predicted - TARGET_SUCCESS)
                + 0.16 * abs(level - BAND_LEVEL[state["band"]])
                + 0.06 * abs(complexity - (BAND_LEVEL[state["band"]] - 1) / 2)
                - 0.32 * exact - 0.12 * pattern - 0.06 * bool(alternate))
        ranked[row.primary_skill_id].append((rank, row.id, content))

    result = []
    used_signatures = set()
    used_targets = set()
    used_passages = set()
    for slot in slots:
        pool = [
            (rank, activity_id, item)
            for rank, activity_id, item in ranked[slot["primarySkillId"]]
            if content_signature(item) not in used_signatures
            and content_signature(item) not in last_prompts and _pair(item) not in last_pairs
        ]
        if not pool:
            result.append(slot)
            used_signatures.add(content_signature(slot))
            continue

        def priority(entry: tuple) -> tuple:
            rank, activity_id, item = entry
            signature = content_signature(item)
            old = activity_id in recent_ids or signature in seen_prompts or _pair(item) in seen_pairs
            return (old, rank + 0.35 * (item["practiceTarget"] in used_targets)
                    + 0.5 * (item.get("passageText") in used_passages), activity_id)

        _, activity_id, item = min(pool, key=priority)
        options = list(item["options"])
        Random(f'{activity_id}:{slot["order"]}').shuffle(options)
        result.append({**item, "order": slot["order"], "options": options})
        used_signatures.add(content_signature(item))
        used_targets.add(item["practiceTarget"])
        if passage := item.get("passageText"):
            used_passages.add(passage)
    return result


def generate_quest(
    db: Session, learner_id: str, lesson: dict, *, now: datetime | None = None,
    model: ReadQuestModel | None = None,
) -> list[dict] | None:
    slots = lesson["activities"]
    if not slots:
        return None
    skills = {slot["primarySkillId"] for slot in slots}
    candidates = [
        row for row in db.scalars(select(Activity).where(
            Activity.id.startswith(PREFIX), Activity.primary_skill_id.in_(skills)
        ).order_by(Activity.id))
        if row.content.get("lessonId") == lesson["id"]
        and row.content.get("publicationStatus") == "published"
    ]
    if not candidates:
        return None
    recent = list(db.scalars(select(Attempt).where(Attempt.child_id == learner_id)
                             .order_by(Attempt.attempted_at.desc(), Attempt.id.desc()).limit(60)))
    previous = list(db.scalars(select(LearningSession.practice_activities).where(
        LearningSession.learner_id == learner_id, LearningSession.lesson_id == lesson["id"],
        LearningSession.practice_activities.is_not(None),
    ).order_by(LearningSession.started_at.desc(), LearningSession.id.desc()).limit(8)))
    latest = {}
    for attempt in recent[:10]:
        latest.setdefault(attempt.activity_id, attempt)
    failed_ids = {activity_id for activity_id, attempt in latest.items() if not attempt.is_correct}
    errors = set()
    if failed_ids:
        for row in db.scalars(select(Activity).where(Activity.id.in_(failed_ids))):
            # Use the curriculum answer, never a learner's submitted text.
            target = row.content.get("practiceTarget")
            if not target:
                target = next((o["label"] for o in row.content.get("options", []) if o.get("isCorrect")), "")
            words = tokenize_text(target)
            if len(words) == 1:
                errors.add(words[0])
    clock = now or datetime.now(UTC)
    errors.update(word for missed in missed_words(db, learner_id, now=clock) for word in tokenize_text(missed))
    states = {skill: skill_state([a for a in recent if a.skill_id == skill], clock) for skill in skills}
    return assemble_quest(candidates, slots, model or current_model(db), states, errors,
                          [quest for quest in previous if quest], {a.activity_id for a in recent})
