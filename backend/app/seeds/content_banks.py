"""Reusable, curriculum-only banks for quest practice."""
from hashlib import sha256

PREFIX = "varied-bank-"
LEVELS = ("beginner", "intermediate", "advanced")

# Each group contains words with the same cue. Blends use explicit grapheme chunks.
SOUND_GROUPS = {
    "skill-ls-init-cons": {"b": "bat bag bell bus", "m": "mat map mug mud", "s": "sun sit sock sand", "t": "top tap ten tub", "f": "fan fin fog fox"},
    "skill-ls-short-vowels": {"short a": "cat bag cap jam", "short e": "bed hen net red", "short i": "pig fin sit lid", "short o": "pot log sock fox", "short u": "cup mud sun rug"},
    "skill-ls-digraphs": {"sh": "ship shop shed shell", "ch": "chip chop chat chin", "th": "thin thick thud thumb", "wh": "when whip whisk whiz"},
}
BLEND_GROUPS = {
    "skill-pb-cvc-a-o": {"at": "cat bat mat rat sat", "an": "fan man pan ran van", "ot": "cot dot hot lot pot", "og": "dog fog hog jog log"},
    "skill-pb-cvc-i-e-u": {"ig": "pig big dig fig wig", "et": "bet get jet net pet", "un": "bun fun run sun", "it": "bit fit hit kit sit"},
    "skill-pb-blends": {"st": "stop step stem stub", "fl": "flag flap flat flip", "gr": "grab grin grip grit", "cl": "clam clap clip clog", "sn": "snap snip snug snob"},
}
SOUND_FRAMES = (
    "Say the {cue} sound. Which choice has that sound?",
    "Read the choices aloud. Find the word with {cue}.",
    "Listen for {cue} as you read each choice. Tap the matching word.",
)
EXTRA_SOUND_FRAMES = (
    "Say {cue}. Point to the word that matches.",
    "Which choice matches {cue} when you say it aloud?",
    "Compare the sounds in the choices. Which one has {cue}?",
)
BLEND_FRAMES = (
    "Read the tiles from left to right. Which word do they make?",
    "Say each tile, then slide the sounds together. Choose the word.",
    "Blend the tiles without a pause, then match the word you hear.",
)
GRAPHEME_SOUNDS = {
    "a": "æ", "e": "ɛ", "i": "ɪ", "o": "ɑ", "u": "ʌ", "c": "k", "g": "ɡ",
    "sh": "ʃ", "ch": "tʃ", "th": "θ", "wh": "w", "ck": "k", "ll": "l", "x": "ks",
}
SIGHT_WORDS = {
    "skill-sw-foundational": {
        "the": ("Close _____ lid.", "Put _____ red pen back.", "Please set _____ clean cup by my bag."),
        "and": ("Get a pen _____ pad.", "Pack a cap _____ a map.", "Bring the red bag _____ the small blue box."),
        "is": ("It _____ wet.", "The red hat _____ on the peg.", "The little pup _____ asleep next to the rug."),
        "a": ("I see _____ cat.", "We found _____ big red bug.", "Mia drew _____ tiny star on the top of her page."),
        "can": ("I _____ hop.", "We _____ fit in the van.", "If we work as a team, we _____ lift the box."),
        "to": ("Go _____ bed.", "We ran _____ the bus.", "After lunch, we went _____ the park with Dad."),
    },
    "skill-sw-actions": {
        "look": ("_____ at me.", "Please _____ at the map.", "Before we turn, _____ at the sign next to the gate."),
        "play": ("Let us _____ tag.", "We can _____ a game.", "After the rain stops, we can _____ a game of tag."),
        "said": ('"Go," _____ Dad.', '"That is my cup," _____ Sam.', '"Please put the lid back on the jar," _____ Mom.'),
        "went": ("We _____ home.", "Mom _____ to the shop.", "After she put on her boots, Mia _____ to the pond."),
        "come": ("_____ with me.", "Can you _____ to my hut?", "When you finish your snack, _____ sit with the group."),
        "help": ("_____ me lift it.", "Can you _____ me fix it?", "Can you _____ me carry this big box up the steps?"),
    },
    "skill-sw-connectors": {
        "because": ("I ran _____ I was late.", "We hid _____ it was loud.", "I took my coat _____ the wind was cold at the bus stop."),
        "when": ("Tell me _____ to go.", "I clap _____ the song ends.", "I will shut the gate _____ the last sheep comes in."),
        "but": ("I ran, _____ I fell.", "I called, _____ no one came.", "We made it to the shop, _____ it had already closed."),
        "so": ("It was hot, _____ I drank.", "The path was wet, _____ we took the bus.", "The shelf was too high, _____ I asked Dad to get the book."),
        "where": ("Show me _____ to sit.", "Point to _____ the dog hid.", "Can you show me _____ you left the bag after lunch?"),
        "if": ("Run _____ I nod.", "We can go _____ it is dry.", "We can have our picnic outside _____ the rain stops before noon."),
    },
}
# Explicit, non-interchangeable distractors for the cloze frames.
SIGHT_WRONG = {
    "the": "then them they", "and": "ant end add", "is": "it in if", "a": "am at as",
    "can": "cap cab cat", "to": "do so no", "look": "book took cook", "play": "plow plate plain",
    "said": "sail sand salad", "went": "wet west rent", "come": "cone comb code", "help": "held helm heap",
    "because": "became before between", "when": "went then what", "but": "bun bud bus",
    "so": "sow son saw", "where": "were wear wheel", "if": "it in is",
}
# Alternate items stay authored where a distractor must be judged against a passage.
PASSAGE_BANK = {
    "skill-comp-recall": [
        ("The Red Bag", "Sam set his red bag by the door. He put his lunch in it.", "What did Sam put in the bag?", "his lunch", "his boots|his hat|his book"),
        ("At the Pond", "Meg saw a duck by the pond. It swam past a log.", "What swam past the log?", "a duck", "a frog|a fish|a dog"),
        ("The Seed Tray", "Jin filled three cups with soil. He planted beans in two cups and peas in the third. He set the cups near a window.", "What grew in the third cup if its seeds sprouted?", "peas", "beans|corn|carrots"),
    ],
    "skill-comp-setting-seq": [
        ("A Wet Walk", "Jo put on boots. Then Jo went out to jump in the mud.", "What did Jo do first?", "put on boots", "went out|jumped in mud|took off boots"),
        ("The Bus Stop", "Ana left the house. She walked to the bus stop and waited. Then she got on the bus.", "Where did Ana wait?", "at the bus stop", "on the bus|inside her house|at school"),
        ("A Kite for the Hill", "Mal taped two sticks together, then tied a string to the kite. At the hill, his sister held the kite while he ran.", "What did Mal do just before going to the hill?", "tied on a string", "ran down the hill|held the kite up|taped the sticks"),
    ],
    "skill-comp-inference": [
        ("The Empty Dish", "The pup sat by its empty dish and licked its lips.", "What does the pup probably want?", "food", "a nap|a ball|a walk"),
        ("The Dark Sky", "Dark clouds rolled in. Bea folded her blanket and took the picnic basket inside.", "Why did Bea probably go inside?", "She thought it might rain.", "She wanted to find a new blanket.|The basket was too heavy.|She was waiting for the sun to rise."),
        ("The Open Gate", "The gate swung in the wind. Straw covered the path outside the pen. Lee took a feed bucket and followed small hoofprints toward the trees.", "What is Lee most likely trying to do?", "bring an animal back", "plant a tree|sweep the path|close the gate with the bucket"),
    ],
}

# Each story has independently keyed questions for recall, sequence and inference.
STORIES = (
    (1, "The Hat", "Jo set a hat on a bench. A gust sent it into the grass. Jo ran to get it.",
     ("What did Jo set on the bench?", "a hat", "a cup|a log|a bag"),
     ("Where did the hat land?", "in the grass", "on the bench|by the door|in a pond"),
     ("Why did Jo run?", "to get the hat back", "to catch a bus|to find a friend|to play a game")),
    (1, "The Shell", "Kim found a shell on the sand. She gave it to her brother. He smiled and put it in his pail.",
     ("What did Kim find?", "a shell", "a rock|a pail|a stick"),
     ("What did Kim do before her brother smiled?", "gave him the shell", "took his pail|dug a hole|put on her hat"),
     ("How did her brother probably feel?", "pleased", "angry|scared|sleepy")),
    (2, "The Missing Bell", "A small bell fell off the red bike. Nia found it along the path. She took it to the shop, where a worker put it back on her bike.",
     ("What fell off the bike?", "a bell", "a tire|a pedal|a basket"),
     ("Where did a worker fix the bike?", "at the shop", "along the path|at the park|in Nia's yard"),
     ("Why did Nia take the bell to the shop?", "to have it put back on", "to trade it for a basket|to sell it|to paint it red")),
    (2, "The Tall Sunflower", "Paz watered a tiny plant every morning. By summer it was taller than the fence. A bee landed on its yellow bloom.",
     ("What landed on the bloom?", "a bee", "a bird|a moth|a fly"),
     ("When was the plant taller than the fence?", "by summer", "on the first morning|before it was watered|the day it was planted"),
     ("Why did Paz probably water the plant?", "to help it grow", "to wash the fence|to cool the bee|to make a puddle")),
    (3, "The Spare Ticket", "Sol and Kai planned to take the ferry. Kai dropped his ticket when he took a map out of his pocket. Sol had bought a spare ticket for a friend who could not come, so he handed it to Kai.",
     ("What was Kai taking out of his pocket?", "a map", "a key|a coin|a snack"),
     ("When did Sol hand Kai the spare ticket?", "after Kai dropped his ticket", "before they planned the trip|when Sol bought the tickets|before Kai took out the map"),
     ("Why was the spare ticket available?", "The friend it was for could not come.", "The ferry was late.|Kai had bought two tickets.|The map came with a ticket.")),
    (3, "Birds at Dusk", "Mara counted six birds on the fence at noon. When she returned at dusk, the fence was empty. Then she heard soft chirps and saw the flock tucked into a nearby hedge, out of the wind.",
     ("How many birds did Mara count at noon?", "six", "four|five|seven"),
     ("Where was the flock when Mara returned at dusk?", "in a hedge", "on the fence|on the roof|by the pond"),
     ("Why might the birds have moved into the hedge?", "to shelter from the wind", "to follow Mara|to find the fence|to see farther")),
)


def _choices(target: str, pool: list[str], level: int) -> list[str]:
    def similarity(word: str) -> int:
        return (3 * (target[-2:] == word[-2:]) + 2 * (target[:1] == word[:1])
                + sum(a == b for a, b in zip(target, word)) - abs(len(target) - len(word)))

    wrong = sorted(set(pool) - {target}, key=lambda word: (similarity(word), word))
    return [target, *(wrong[-3:] if level > 1 else wrong[:2])]


def _activity(lesson: dict, skill: str, template: str, target: str, level: int,
              kind: str, prompt: str, choices: list[str], **fields) -> dict:
    key = sha256(f"{skill}:{template}:{target}".encode()).hexdigest()[:20]
    activity_id = PREFIX + key
    return {
        "id": activity_id, "lessonId": lesson["id"], "primarySkillId": skill,
        "type": kind, "difficulty": LEVELS[level - 1], "templateId": template,
        "practiceTarget": target, "prompt": prompt, "order": 1,
        "estimatedDurationSeconds": 45, "publicationStatus": "published",
        "explanation": f"The answer is {choices[0]}.",
        "encouragementSuccess": "Well done!", "encouragementRetry": "Take another look.",
        "options": [{"id": f"{activity_id}-{i}", "label": word, "isCorrect": i == 0}
                    for i, word in enumerate(choices)],
        **fields,
    }


def _tiles(word: str) -> list[dict]:
    tiles = []
    while word:
        pair = word[:2]
        grapheme = pair if len(pair) == 2 and pair in GRAPHEME_SOUNDS else word[0]
        sound = GRAPHEME_SOUNDS.get(grapheme, grapheme)
        tiles.append({"letter": grapheme.upper(), "sound": f"/{sound}/", "audioLabel": grapheme})
        word = word[len(grapheme):]
    return tiles


def quest_bank(curriculum: dict, replays: list[dict]):
    replay_by_id = {item["sourceId"]: item for item in replays}
    for lesson in curriculum["lessons"]:
        skill = lesson["activities"][0]["primarySkillId"]
        for level in range(1, 4):
            if skill in SOUND_GROUPS or skill in BLEND_GROUPS:
                sound = skill in SOUND_GROUPS
                groups = SOUND_GROUPS[skill] if sound else BLEND_GROUPS[skill]
                for pattern, words in groups.items():
                    for target in words.split():
                        wrong = [w for cue, group in groups.items() for w in group.split()
                                 if not sound or cue != pattern]
                        choices = _choices(target, wrong, level)
                        if sound:
                            cue = pattern if pattern.startswith("short") else f"/{pattern}/"
                            for version, frames in enumerate((SOUND_FRAMES, EXTRA_SOUND_FRAMES)):
                                location = "as its vowel sound" if pattern.startswith("short") else "at its start"
                                prompt = f"{frames[level - 1].format(cue=cue)} Listen for it {location}."
                                yield _activity(
                                    lesson, skill, f"sound-{pattern}-{level}-{version}", target, level,
                                    "multiple-choice-sound", prompt, choices, practicePattern=pattern,
                                )
                            yield _activity(
                                lesson, skill, f"followup-blend-{level}", target, level,
                                "phonics-blending", BLEND_FRAMES[level - 1], choices,
                                practicePattern=pattern, followupOnly=True,
                                blendedTarget=target, phonicsTiles=_tiles(target),
                            )
                        else:
                            yield _activity(
                                lesson, skill, f"blend-{level}", target, level, "phonics-blending",
                                BLEND_FRAMES[level - 1], choices, practicePattern=pattern,
                                blendedTarget=target, phonicsTiles=_tiles(target),
                            )
                            other_families = [w for family, group in groups.items()
                                              if family != pattern for w in group.split()]
                            cue = (f"starts with {pattern}" if skill == "skill-pb-blends"
                                   else f"ends with {pattern}")
                            yield _activity(
                                lesson, skill, f"followup-family-{pattern}-{level}", target, level,
                                "multiple-choice-sound",
                                ("Which word", "Read each choice. Which word",
                                 "Say the choices aloud. Which word")[level - 1] + f" {cue}?",
                                _choices(target, other_families, level), practicePattern=pattern,
                                followupOnly=True,
                            )
            elif skill in SIGHT_WORDS:
                for target, frames in SIGHT_WORDS[skill].items():
                    yield _activity(
                        lesson, skill, f"cloze-{level}", target, level, "sight-word-cloze",
                        "Choose the word that completes the sentence.",
                        _choices(target, SIGHT_WRONG[target].split(), level),
                        contextSentenceWithBlank=frames[level - 1],
                    )
            else:
                title, passage, question, answer, wrong = PASSAGE_BANK[skill][level - 1]
                yield _activity(
                    lesson, skill, f"passage-{level}", answer, level, "reading-comprehension",
                    question, [answer, *wrong.split("|")], passageTitle=title,
                    passageText=passage, corpusExemplar=True,
                )
        if skill in PASSAGE_BANK:
            question_index = list(PASSAGE_BANK).index(skill)
            for index, (level, title, passage, *questions) in enumerate(STORIES, start=1):
                question, answer, wrong = questions[question_index]
                yield _activity(
                    lesson, skill, f"story-{index}", answer, level, "reading-comprehension",
                    question, [answer, *wrong.split("|")], passageTitle=title,
                    passageText=passage, corpusExemplar=True,
                )
            for source in lesson["activities"]:
                options = source["options"]
                correct = next(option["label"] for option in options if option["isCorrect"])
                wrong = [option["label"] for option in options if not option["isCorrect"]]
                entries = [(source, [correct, *wrong], False)]
                if replay := replay_by_id.get(source["id"]):
                    entries.append(({**source, **replay["content"]}, replay["answers"], True))
                for entry, choices, exemplar in entries:
                    yield _activity(
                        lesson, skill, f"{source['id']}-{exemplar}", choices[0],
                        LEVELS.index(source["difficulty"]) + 1, source["type"],
                        entry["prompt"], choices, passageTitle=entry["passageTitle"],
                        passageText=entry["passageText"], corpusExemplar=exemplar,
                    )


def content_signature(activity: dict) -> tuple:
    """Compare what the learner sees, independent of choice order and boilerplate."""
    return tuple(activity.get(field, "") for field in ("passageText", "contextSentenceWithBlank", "prompt")) + (
        activity.get("blendedTarget", ""),
        activity.get("practicePattern", "") if activity.get("type") == "multiple-choice-sound" else "",
    )


def practice_text(activity: dict) -> str:
    if frame := activity.get("contextSentenceWithBlank"):
        return frame.replace("_____", activity["practiceTarget"])
    return activity.get("passageText") or activity["practiceTarget"]
