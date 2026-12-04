"""Train the ReadQuest language and learner models from the configured database.

Usage:  python -m app.ml.train [--output DIR] [--report] [--dry-run]
Reads DATABASE_URL; writes readquest_model.json to READQUEST_MODEL_DIR (or --output).
"""

import argparse
import json
import logging
import statistics
import subprocess
from pathlib import Path

from app.db import SessionLocal
from app.ml.corpus import build_documents
from app.ml.difficulty import DifficultyEstimator
from app.ml.lm import NgramLanguageModel
from app.ml.model import NoTrainingContentError, held_out_perplexity, model_dir, train_model

logger = logging.getLogger(__name__)


def ablation_report(db, *, group_duplicates: bool = False) -> list[dict]:
    report = []
    for include_prompts in (True, False):
        documents = build_documents(db, include_prompts=include_prompts)
        if not documents:
            continue
        levels = [document.level for document in documents]
        for order in (3, 2):
            for discount in (0.75, None):
                for use_spelling in (False, True):
                    lm = NgramLanguageModel(order, discount).fit(
                        sentence for document in documents for sentence in document.sentences
                    )
                    estimator, rows = DifficultyEstimator.fit(
                        lm, documents, use_spelling=use_spelling, group_duplicates=group_duplicates
                    )
                    scores = [estimator.index(rows[document.id]) for document in documents]
                    correlation = (
                        statistics.correlation(scores, levels)
                        if len(set(scores)) > 1 and len(set(levels)) > 1 else None
                    )
                    report.append({
                        "includePrompts": include_prompts,
                        "groupExactDuplicates": group_duplicates,
                        "documents": len(documents),
                        "tokens": sum(len(document.tokens) for document in documents),
                        "vocabularyIncludingEOS": len(lm.vocabulary),
                        "order": order,
                        "discount": discount if discount is not None else "count-of-counts",
                        "characterTrigram": use_spelling,
                        "legacyPerplexity": round(held_out_perplexity(
                            documents, rows, legacy_weighting=True
                        ), 4),
                        "perplexity": round(held_out_perplexity(documents, rows), 4),
                        "pearsonLevel": round(correlation, 4) if correlation is not None else None,
                    })
    if not report:
        raise NoTrainingContentError("The database contains no published content to evaluate.")
    return report


def git_commit() -> str:
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=Path(__file__).resolve().parent,
            stderr=subprocess.DEVNULL,
            text=True,
        ).strip() or "unknown"
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=None, help="artifact directory")
    parser.add_argument("--report", action="store_true", help="print training metadata")
    parser.add_argument("--dry-run", action="store_true", help="train without saving an artifact")
    parser.add_argument("--ablation", action="store_true", help="compare curriculum-only LODO metrics")
    parser.add_argument("--group-duplicates", action="store_true",
                        help="with --ablation, hold out identical tokenized documents together")
    args = parser.parse_args(argv)
    try:
        with SessionLocal() as db:
            if args.ablation:
                print(json.dumps(ablation_report(db, group_duplicates=args.group_duplicates), indent=2))
                return 0
            model = train_model(db)
    except NoTrainingContentError as error:
        parser.exit(
            1,
            f"{error} Load published curriculum and retry. "
            "For the Docker development stack, run `make seed` first.\n",
        )
    model.metadata.setdefault("gitCommit", git_commit())
    logger.info(
        "Trained %s with fingerprint %s",
        model.metadata["version"],
        model.metadata["fingerprint"],
    )
    logger.info("Language model: %s", model.metadata["languageModel"])
    logger.info("Success model: %s", model.metadata["successModel"])
    if args.dry_run:
        logger.info("Dry run finished without saving an artifact.")
    else:
        path = model.save(args.output or model_dir())
        logger.info("Saved %s to %s", model.metadata["version"], path)
    if args.report:
        print(json.dumps(model.metadata, indent=2, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
