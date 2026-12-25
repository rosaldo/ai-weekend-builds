#!/usr/bin/env python3
"""Ask your own past for advice.

    python3 mentor.py                   your own files
    python3 mentor.py -d sample-data    the invented ones

Every answer cites the files it came from. When an answer involves a person you
know, a short message to them is saved in drafts/. Nothing is ever sent.
"""
import argparse
import hashlib
import json
import math
import re
from datetime import date
from pathlib import Path

from local_model import CHAT_MODEL, EMBED_MODEL, chat, embed

TOP = 5             # how many files the model gets to read per question
MAX_CHARS = 2500    # how much of each file

SYSTEM = """You are my mentor. You know my work only through my own notes, which come with each question.
Answer from those notes. After every claim, cite the file it came from in square brackets, like [lessons/example.md].
If a person in the notes could help, name them and say why.
Never invent a memory, and never stretch a note to fit a question it is not about.
Be direct and short, the way a friend who has watched me work would be."""

# A small model would rather stretch a note than admit it has nothing, so this is
# asked on its own, before the answer, and the code acts on it.
CHECK = """You decide whether my notes are about my question. Be strict.
A general lesson about work does not cover a question on a different subject.

Examples, with notes about a late kitchen delivery and a colleague, Bo, who is good at plumbing:
question: "the supplier is late again, what now?" question_topic: "late deliveries" covered: true
question: "who can fix a leaking pipe?" question_topic: "plumbing" covered: true
question: "how do I give a good speech?" question_topic: "public speaking" covered: false
question: "what did I learn about taxes?" question_topic: "taxes" covered: false

quote: the one sentence in my notes closest to the question, copied exactly.
question_topic: the subject of the question, in one to three words.
covered: true only if the quote is about question_topic itself.

My notes:
{notes}

question: "{question}\""""

CHECK_SHAPE = {
    "type": "object",
    "required": ["quote", "question_topic", "covered"],
    "properties": {"quote": {"type": "string"}, "question_topic": {"type": "string"},
                   "covered": {"type": "boolean"}},
}

DRAFT = """Write a short message from me to {name}, asking for help with this: {question}

What I know about them:
{person}

Three to five sentences, warm and plain. Mention the last thing we did together only if it is written above.
Ask for one specific thing. Do not invent facts, dates or plans. Return only the message."""


# ===== retrieval =====

def load_notes(root):
    notes = {}
    for folder in ("lessons", "people"):
        for path in sorted((root / folder).glob("*.md")):
            if not path.name.startswith("_"):
                notes[f"{folder}/{path.name}"] = path.read_text(encoding="utf-8")[:MAX_CHARS]
    return notes


def build_index(root, notes):
    """Embed what is new or changed, and reuse the rest from index.json."""
    path = root / "index.json"
    old = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    index, missing = {}, []
    for name, text in notes.items():
        key = hashlib.sha256(f"{EMBED_MODEL}\n{text}".encode()).hexdigest()
        if old.get(name, {}).get("key") == key:
            index[name] = old[name]
        else:
            missing.append((name, key))
    for start in range(0, len(missing), 16):
        batch = missing[start:start + 16]
        # EmbeddingGemma was trained with these prefixes, so notes and questions each get theirs.
        vectors = embed([f"title: {name} | text: {notes[name]}" for name, _ in batch])
        for (name, key), vector in zip(batch, vectors):
            index[name] = {"key": key, "vector": vector}
    if missing or len(old) != len(index):
        path.write_text(json.dumps(index), encoding="utf-8")
    return index


def cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    return dot / ((math.hypot(*a) * math.hypot(*b)) or 1)


def retrieve(question, index):
    vector = embed([f"task: search result | query: {question}"])[0]
    scored = [(cosine(vector, item["vector"]), name) for name, item in index.items()]
    return [name for _, name in sorted(scored, reverse=True)[:TOP]]


# ===== people =====

def is_covered(question, pieces, model):
    """Whether the notes are about the question at all."""
    try:
        reply = json.loads(chat([{"role": "user", "content": CHECK.format(
            notes=pieces, question=question)}], model, CHECK_SHAPE))
        return reply["covered"]
    except (ValueError, KeyError):
        return True         # a broken check should not block an answer


def person_name(text):
    first = text.lstrip().splitlines()[0] if text.strip() else ""
    return first.lstrip("# ").strip()


def people_in(answer, notes):
    """Everyone with a file in people/ whose full or first name appears in the answer."""
    found = []
    for name, text in notes.items():
        person = person_name(text)
        if not name.startswith("people/") or not person:
            continue
        for form in (person, person.split()[0]):
            if re.search(rf"\b{re.escape(form)}\b", re.sub(r"\[[^\]]*\]", "", answer)):
                found.append((name, person))
                break
    return found


def save_draft(root, file, person, question, notes, model):
    # You need their address and the message does not, so that line stays out of the prompt.
    about = "\n".join(line for line in notes[file].splitlines()
                      if not line.startswith("- How to reach them:"))
    message = chat([{"role": "user", "content": DRAFT.format(
        name=person, question=question, person=about)}], model)
    folder = root / "drafts"
    folder.mkdir(exist_ok=True)
    stem = f"{date.today().isoformat()}-{Path(file).stem}"
    path, number = folder / f"{stem}.md", 2
    while path.exists():
        path, number = folder / f"{stem}-{number}.md", number + 1
    path.write_text(f"# Draft to {person}\n\n- About: {question}\n- From: {file}\n"
                    f"- Status: not sent\n\n{message}\n", encoding="utf-8")
    return path


# ===== the conversation =====

def main():
    parser = argparse.ArgumentParser(description="Chat with a mentor made of your own notes")
    parser.add_argument("-d", dest="root", type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument("-m", dest="model", default=CHAT_MODEL)
    args = parser.parse_args()

    notes = load_notes(args.root)
    if not notes:
        raise SystemExit("no lessons or people yet. Run split.py first, or try: "
                         "python3 mentor.py -d sample-data")
    index = build_index(args.root, notes)
    print(f"{len(notes)} notes loaded. Ask a question, or press Enter on an empty line to leave.")

    history = []
    while True:
        try:
            question = input("\nyou: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not question:
            break

        # A follow-up such as "why?" says little alone, so it is read with the last question.
        # Anything longer stands alone, or the old topic would leak into the new one.
        full = question
        if history and len(question.split()) < 5:
            full = f"{history[-2]['content']} {question}"
        names = retrieve(full, index)
        pieces = "\n\n".join(f"[{name}]\n{notes[name]}" for name in names)
        covered = is_covered(full, pieces, args.model)
        if not covered:
            print("\nmentor: I do not know, because your notes do not cover this. "
                  "What happened the last time it came up?")
            print("\nread for this answer: " + ", ".join(names))
            continue
        answer = chat([{"role": "system", "content": SYSTEM}, *history[-6:],
                       {"role": "user", "content": f"My notes:\n\n{pieces}\n\nMy question: {question}"}],
                      args.model)
        print(f"\nmentor: {answer}")
        print("\nread for this answer: " + ", ".join(names))
        for cited in sorted(set(re.findall(r"(?:lessons|people)/[\w.-]+\.md", answer)) - set(names)):
            print(f"careful: it cited {cited}, which it was not given")

        history += [{"role": "user", "content": question}, {"role": "assistant", "content": answer}]
        for file, person in people_in(answer, {n: notes[n] for n in names}):
            path = save_draft(args.root, file, person, question, notes, args.model)
            print(f"draft for {person} saved in {path.parent.name}/{path.name}, not sent")


if __name__ == "__main__":
    main()
