"""Authored demo passages for the upper read-aloud levels."""
from app.utils.tokenizer import tokenize_text

PASSAGES = (
    "Mina dug a small hole beside the shed. She dropped in a bean and covered it with soft soil. Each day she checked for a green shoot.",
    "When the path turned muddy, Leo and his aunt followed the stones along the edge. At the bend they stopped to watch a heron stand quite still in the shallow water.",
    "On Saturday, the class brought empty jars to the garden. They collected rainwater from a barrel and compared how much each jar held. The widest jar looked small but held the most.",
    "A strong wind knocked a branch across the trail. Instead of trying to move it alone, Amira marked the spot on her map and told the park ranger. Together they found a safer path around the branch.",
    "The children built three paper bridges. One lay flat, one was folded in half, and one had a row of narrow folds. As they added coins, they noticed that the folded paper spread the weight across more of the bridge.",
    "After several dry weeks, the marsh began to shrink. Birds gathered around the remaining pools, where insects were easier to find. A naturalist recorded which species arrived first and returned the following week to see whether a storm had changed their behavior.",
    "Although the old mill no longer ground grain, its wheel still turned after heavy rain. A community group measured the stream through each season before proposing a small generator. They wanted to produce useful electricity while preserving the flow that fish and other wildlife depended on.",
)


SENTENCES = (
    "The striped kitten slept beneath the wooden chair.",
    "When the bell rang, we carried our lunches outside.",
    "A squirrel leaped between two branches and shook loose a shower of drops.",
    "Before taking the boat across the lake, the captain checked every life jacket.",
    "The volunteers sorted the donated coats by size before delivering them to the shelter.",
    "Because the creek often flooded after a storm, the engineers raised the footbridge above the high-water mark.",
    "Although the measurements varied slightly, the researchers repeated the experiment until they could explain the difference.",
)
WORDS = ("sunlight", "pocket", "branches", "gentle", "volunteer", "engineers", "measurements")


def upper_reading_texts(skills_by_type: dict[str, str]) -> list[dict]:
    return [
        {
            "id": f"demo-bank-{kind}-text-{level}",
            "activity_id": f"demo-bank-read-{kind}-{level}",
            "skill_id": skills_by_type[kind],
            "activity_type": f"read_aloud_{kind}",
            "difficulty": level,
            "text_type": kind,
            "text": text,
            "expected_words": tokenize_text(text),
        }
        for kind, texts in (("word", WORDS), ("sentence", SENTENCES), ("passage", PASSAGES))
        for level, text in enumerate(texts, start=4)
    ]
