"""Text difficulty estimation backed by the trained language model."""

import math
import statistics
from collections.abc import Sequence

from app.ml.corpus import Document
from app.ml.lm import NgramLanguageModel

FEATURES = ("surprisal", "wordLength", "sentenceLength", "unseenWordRate")
WEIGHTS = (0.40, 0.25, 0.20, 0.15)
CHAR_FEATURE = "unseenWordSpellingSurprisal"


def spellings(sentences: Sequence[list[str]]) -> list[list[str]]:
    return [list(word) for sentence in sentences for word in sentence]


def raw_features(
    lm: NgramLanguageModel,
    sentences: Sequence[list[str]],
    spelling: NgramLanguageModel | None = None,
) -> tuple[float, ...]:
    tokens = [word for sentence in sentences for word in sentence]
    if not tokens:
        return (0.0,) * (len(FEATURES) + (spelling is not None))
    surprisal = [value for sentence in sentences if sentence for value in lm.surprisals(sentence)]
    unseen = [word for word in tokens if word not in lm.vocabulary]
    features = (
        sum(surprisal) / len(surprisal),
        sum(len(word) for word in tokens) / len(tokens),
        len(tokens) / len(sentences),
        len(unseen) / len(tokens),
    )
    if spelling is None:
        return features
    # Weight spelling difficulty by how often a reader encounters unfamiliar words.
    burden = sum(
        sum(spelling.surprisals(list(word))[:-1]) / len(word) for word in unseen
    ) / len(tokens)
    return (*features, burden)


class DifficultyEstimator:
    """Maps a text to a 0..1 reading-difficulty index (higher is harder)."""

    def __init__(
        self, lm: NgramLanguageModel, scaler: dict[str, list[float]],
        spelling: NgramLanguageModel | None = None,
    ) -> None:
        self.lm = lm
        self.scaler = scaler
        self.spelling = spelling

    @classmethod
    def fit(
        cls, lm: NgramLanguageModel, documents: Sequence[Document],
        *, use_spelling: bool = False, group_duplicates: bool = False,
    ) -> tuple["DifficultyEstimator", dict[str, tuple[float, ...]]]:
        """Fit scaling statistics using leave-one-document-out features."""
        spelling = NgramLanguageModel(order=3).fit(
            chars for document in documents for chars in spellings(document.sentences)
        ) if use_spelling else None
        rows: dict[str, tuple[float, ...]] = {}
        groups: dict[tuple, list[Document]] = {}
        for document in documents:
            key = tuple(map(tuple, document.sentences)) if group_duplicates else (document.id,)
            groups.setdefault(key, []).append(document)
        for group in groups.values():
            sentences = [sentence for document in group for sentence in document.sentences]
            chars = spellings(sentences) if spelling is not None else []
            lm.remove(sentences)
            if spelling is not None:
                spelling.remove(chars)
            try:
                features = raw_features(lm, group[0].sentences, spelling)
                rows.update((document.id, features) for document in group)
            finally:
                if spelling is not None:
                    spelling.add(chars)
                lm.add(sentences)
        means, deviations = [], []
        for column in range(len(FEATURES) + use_spelling):
            values = [row[column] for row in rows.values()] or [0.0]
            means.append(statistics.fmean(values))
            deviations.append(statistics.pstdev(values) or 1.0)
        return cls(lm, {"mean": means, "std": deviations}, spelling), rows

    def index(self, features: Sequence[float]) -> float:
        weights = (*WEIGHTS[:-1], 0.075, 0.075) if self.spelling is not None else WEIGHTS
        z = sum(
            weight * (value - mean) / std
            for weight, value, mean, std in zip(
                weights, features, self.scaler["mean"], self.scaler["std"], strict=True
            )
        )
        return 1 / (1 + math.exp(-max(-500, min(500, 1.5 * z))))

    def difficulty(self, sentences: Sequence[list[str]]) -> float:
        return self.index(raw_features(self.lm, sentences, self.spelling))
