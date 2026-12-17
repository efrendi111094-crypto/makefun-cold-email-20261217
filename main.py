#!/usr/bin/env python3
"""Reusable cold-email formula (make.fun judged-text entry).

The formula is assembled from labelled parts -- subject variants, a
personalised opener, one call to action and a follow-up -- and checked
against the 1,000-character gate before it is written out.
"""

import os

MAX_CHARS = 1000  # gate: entry.txt must be 1..1000 characters

SUBJECTS = [
    "{{first_name}}, quick idea for {{company}}",
    "{{company}} + {{result}}?",
    "Saw {{trigger}} at {{company}}",
    "15 min on {{pain_point}}?",
]

OPENER = (
    "Saw {{company}} {{trigger: e.g. just hired 3 reps / launched a new "
    "product}} \u2014 congrats. Teams at that stage usually run into "
    "{{pain_point}} next, and it quietly costs them {{cost: hours, "
    "revenue or churn}}."
)

PITCH = (
    "We help teams like {{similar_company}} get {{result_with_number: "
    "e.g. 31% more booked meetings}} with {{product}}, live in "
    "{{timeframe}}, without {{common_objection: e.g. ripping out "
    "your current stack}}."
)

CTA = (
    "Open to a 15-minute look on {{day}}? If it is not a fit, say so "
    "and I will close the loop \u2014 no hard feelings."
)

FOLLOW_UP = (
    "Hi {{first_name}} \u2014 floating this back up. Worth 15 minutes "
    "this week, or should I check back next quarter? Either answer "
    "helps me plan. \u2014 {{sender_name}}"
)


def build_text() -> str:
    lines = ["SUBJECT (pick one):"]
    lines += [f"{i}. {s}" for i, s in enumerate(SUBJECTS, start=1)]
    lines += [
        "",
        "Hi {{first_name}},",
        "",
        OPENER,
        "",
        PITCH,
        "",
        CTA,
        "",
        "\u2014 {{sender_name}}, {{title}} at {{your_company}}",
        "",
        "FOLLOW-UP (send day 3, same thread):",
        FOLLOW_UP,
    ]
    return "\n".join(lines) + "\n"


def validate(text: str) -> None:
    # Structure: 4 distinct subject variants, opener, CTA, follow-up.
    assert len(SUBJECTS) == 4 and len(set(SUBJECTS)) == 4
    for subject in SUBJECTS:
        assert len(subject) <= 45, f"subject too long for a phone: {subject}"
        assert subject in text
    # Every placeholder a rep must fill is present and clearly braced.
    for token in ("{{first_name}}", "{{company}}", "{{trigger",
                  "{{pain_point}}", "{{similar_company}}",
                  "{{result_with_number", "{{product}}", "{{day}}",
                  "{{sender_name}}"):
        assert token in text, f"missing placeholder: {token}"
    assert text.count("{{") == text.count("}}"), "unbalanced placeholders"
    # Exactly one ask in the main email; the follow-up is labelled.
    assert text.count("15-minute look") == 1
    assert "FOLLOW-UP (send day 3" in text
    # Gate: UTF-8 text of 1..1000 characters, not only whitespace.
    assert text.strip(), "entry must not be blank"
    assert 1 <= len(text) <= MAX_CHARS, f"gate: {len(text)} chars > {MAX_CHARS}"


def main() -> None:
    text = build_text()
    validate(text)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
    with open(path, encoding="utf-8") as fh:
        written = fh.read()
    assert written == text, "read-back mismatch"
    print(written, end="")
    print(f"[{len(written)} characters, gate <= {MAX_CHARS}: OK]")


if __name__ == "__main__":
    main()
