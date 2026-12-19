"""What a judge is sent, and what its reply lines mean."""

import json
import os
import re

from judged_loop.anchors import person_anchor
from judged_loop.files import picture_data, picture_type, pieces_of, read_text

TEXT_LIMIT = 60000  # characters of one text file sent to a judge, about 15,000 tokens
TEMPLATES = os.path.join(os.path.dirname(os.path.realpath(__file__)), "..", "..", "prompts")
REPLY_LINE = re.compile(r"(OVERALL|FAULT|CLAIM\s*\d+)\s*[=:]\s*(.*)$", re.IGNORECASE)


def template(name):
    return os.path.join(TEMPLATES, name)


def prompt_sections(path, name):
    """The `=== NAME` sections of the project's copy of a prompt. One that the copy lacks, because it was made
    before that section existed, comes from the template."""
    return {**sections(template(name)), **sections(path)}


def sections(path):
    found = {}
    name = None
    for line in read_text(path).splitlines():
        heading = re.match(r"=== (.+)$", line)
        if heading:
            name = heading.group(1).strip()
            found[name] = []
        elif name:
            found[name].append(line)
    return {name: "\n".join(lines).strip() for name, lines in found.items()}


def text_block(text):
    return {"type": "text", "text": text}


def file_blocks(files):
    """[(label, path)] as the parts of a message."""
    blocks = []
    for label, path in files:
        media_type = picture_type(path)
        if media_type:
            source = {"type": "base64", "media_type": media_type, "data": picture_data(path)}
            blocks += [text_block(f"{label}:"), {"type": "image", "source": source}]
        else:
            blocks.append(text_block(f"{label}:\n{read_text(path, TEXT_LIMIT)}"))
    return blocks


def message(content):
    return json.dumps({"type": "user", "message": {"role": "user", "content": content}})


class Briefing:
    """What every session with one of the two prompts is told before the first piece of the work."""

    def __init__(self, loop, texts, reference_blocks):
        self.loop = loop
        self.texts = texts
        self.reference_blocks = reference_blocks

    def opening(self, judged_person_item):
        intro = self.texts["INTRO"].replace("{WANTED}", self.loop.section.wanted)
        references = self.texts["REFERENCES" if self.reference_blocks else "NO REFERENCES"]
        blocks = [text_block(intro), text_block(references), *self.reference_blocks]
        return blocks + self.person_blocks(judged_person_item)

    def person_blocks(self, judged_person_item):
        """The items a person judged, each with its files and the person's words, word for word. The item that is
        being judged itself is left out, because a judge told the verdict on the set in front of it repeats it."""
        blocks = []
        for item in self.loop.section.person:
            if item.is_reference or item.number != judged_person_item:
                blocks += person_item_blocks(self.loop, item)
        return [text_block(self.texts["PERSON"]), *blocks] if blocks else []


def person_item_blocks(loop, item):
    label = f"{item.word} example {item.number}"
    head = f"{label.capitalize()}. The owner's words about it: \"{item.words}\""
    if item.is_reference:
        return [text_block(f"{head}\nIts files are in the reference material above: {', '.join(item.references)}.")]
    anchor = person_anchor(loop, item)
    if not anchor:
        return [text_block(head)]
    if os.path.isfile(anchor):  # it keeps the name the person knew it by, not the anchor's
        files = [(f"{label}: {os.path.basename(item.full_path)}", anchor)]
    else:
        files = [
            (f"{label}{after_comma(piece)}: {name}", path) for piece, files in pieces_of(anchor) for name, path in files
        ]
    return [text_block(f"{head}\nIts files follow." if files else head), *file_blocks(files)]


def after_comma(name):
    return f", {name}" if name else ""


def reply_lines(reply):
    """{KEY: [values]} for the OVERALL, FAULT and CLAIM n lines of a reply."""
    found = {}
    for line in reply.splitlines():
        match = REPLY_LINE.match(line.strip().lstrip("-*>• ").strip("`*").strip())
        if match:
            key = re.sub(r"\s+", " ", match.group(1).upper())
            found.setdefault(key, []).append(match.group(2).strip().strip("`*").strip())
    return found


def parse_piece(reply):
    """A judge's reply on one piece: its overall sentence and zero or more faults. A text instead says why the
    reply cannot be read."""
    lines = reply_lines(reply)
    overall = lines.get("OVERALL", [""])[0]
    if not overall:
        return "the OVERALL line is missing"
    faults = [parse_fault(line) for line in lines.get("FAULT", [])]
    for fault in faults:
        if isinstance(fault, str):
            return fault
    return {"overall": overall, "faults": faults}


def parse_fault(line):
    parts = [part.strip() for part in line.split("|")]
    if len(parts) < 5:
        return (
            "a FAULT line has fewer than five fields (wanted | shown instead | part | major or minor | "
            f"confidence): {line[:80]!r}"
        )
    *wanted, shown, part, rating, confidence = parts
    severity = re.match(r"[a-z]*", rating.lower().strip("*`[]<> ")).group(0)
    digit = re.search(r"[1-5]", confidence)
    if severity not in ("major", "minor"):
        return f"a FAULT line rates {rating!r}, not major or minor"
    if not digit:
        return f"a FAULT line's confidence is {confidence!r}, not 1 to 5"
    if not part:
        return "a FAULT line names no part"
    return {
        "wanted": " | ".join(wanted),
        "shown": shown,
        "part": part,
        "sev": severity,
        "conf": int(digit.group(0)),
    }


def parse_claims(reply, expected):
    """The second pass's answers to claims 1 to `expected`, or a text that says why they cannot be read."""
    lines = reply_lines(reply)
    claims = []
    for number in range(1, expected + 1):
        if f"CLAIM {number}" not in lines:
            return f"the CLAIM {number} line is missing"
        answer = lines[f"CLAIM {number}"][-1]
        at_end = re.search(r"\b(CONFIRM|REJECT)(ED|S)?\b\W*$", answer, re.IGNORECASE)
        verdict = at_end or re.match(r"\W*(CONFIRM|REJECT)\b", answer, re.IGNORECASE)
        if not verdict:
            return f"CLAIM {number} does not end in CONFIRM or REJECT"
        claims.append({"confirm": verdict.group(1).upper() == "CONFIRM", "why": answer[:300]})
    return {"claims": claims}
