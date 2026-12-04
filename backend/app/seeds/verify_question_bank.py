"""Audit the authored fixtures and the installed adaptive practice bank."""
import json
from collections import Counter, defaultdict

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import SessionLocal
from app.models.curriculum import Activity, ReadingText
from app.seeds.content_banks import PREFIX, content_signature
from app.services.curriculum import curriculum
from app.utils.tokenizer import tokenize_text


def audit(session: Session) -> dict:
    authored = [row for lesson in curriculum()["lessons"] for row in lesson["activities"]]
    prompts = Counter(item["prompt"] for item in authored)
    targets = Counter(option["label"].casefold() for item in authored
                      for option in item["options"] if option.get("isCorrect"))
    rows = list(session.scalars(select(Activity).order_by(Activity.id)))
    bank = [row for row in rows if row.id.startswith(PREFIX)
            and row.content.get("publicationStatus") == "published"]
    reading = list(session.scalars(select(ReadingText)))
    coverage = defaultdict(set)
    read_levels = defaultdict(set)
    for row in bank:
        coverage[row.primary_skill_id].add(row.difficulty)
    for text in reading:
        read_levels[text.text_type.value].add(text.level)
    errors = []
    for row in bank:
        options = row.content["options"]
        labels = [option["label"].casefold() for option in options]
        if len(labels) < 3 or len(set(labels)) != len(labels) or sum(o["isCorrect"] for o in options) != 1:
            errors.append(row.id)
    errors.extend(text.id for text in reading if tokenize_text(text.text) != text.expected_words)
    expected_skills = {item["primarySkillId"] for item in authored}
    missing_levels = {
        skill: sorted({1, 2, 3} - coverage[skill]) for skill in sorted(expected_skills)
        if coverage[skill] != {1, 2, 3}
    }
    missing_read_levels = sorted(set(range(1, 11)) - {text.level for text in reading})
    return {
        "authoredDuplicatePrompts": {text: n for text, n in prompts.items() if n > 1},
        "authoredRepeatedAnswers": {word: n for word, n in targets.most_common() if n > 1},
        "legacyVariants": sum(row.id.startswith("varied-") and not row.id.startswith(PREFIX) for row in rows),
        "bankActivities": len(bank),
        "distinctQuestionSignatures": len({content_signature(row.content) for row in bank}),
        "missingStandardLevels": missing_levels,
        "readAloudLevelsByType": {kind: sorted(levels) for kind, levels in sorted(read_levels.items())},
        "missingReadAloudLevels": missing_read_levels,
        "invalidRows": errors,
    }


def main() -> int:
    with SessionLocal() as session:
        report = audit(session)
    print(json.dumps(report, indent=2))
    return int(bool(report["invalidRows"] or report["missingStandardLevels"]
                    or report["missingReadAloudLevels"]))


if __name__ == "__main__":
    raise SystemExit(main())
