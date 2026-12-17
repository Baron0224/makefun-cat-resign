#!/usr/bin/env python3
"""The Cat's One-Line Resignation (prep v1).

Gate: program writes /output/entry.txt, UTF-8, 1-200 chars
AND at most 25 words: a house cat formally resigns its
job of living with its human, treating feeding, litter,
and 6 a.m. yowling as employment terms.

Judge criteria, in order:
1. Funniest on first read.
2. Most relatable: real cat-owner grievances.
3. Most original, in a formal-resignation voice.

Candidates judged against the criteria:
- DRAFT A: "Please accept my resignation. The litter
  box was not cleaned, the bowl was half-full, and I
  have standards." Formal voice (3) and relatable
  terms (2), but three stacked clauses diffuse the
  punchline instead of landing one beat (1).
- DRAFT B: "Effective immediately, I quit. My 6 a.m.
  wake-up calls were unappreciated and my naps were
  interrupted." Relatable (2), but "quit" plus two
  grievances reads like a complaint, not a formal
  resignation with a twist (1, 3).
- DRAFT C: "Please accept my resignation. Seven years
  of 6 a.m. yowling, and still no promotion to the
  good chair." Formal opening (3), the 6 a.m. yowl is
  every owner's lived term of employment (2), and the
  denied promotion to the good chair is one concrete,
  original grievance landing on the last words (1).

WINNER (102 chars, 18 words): DRAFT C. Seven years of
dawn service without promotion is the resignation every
cat owner recognises, in proper letter form.
"""
import os

ENTRY = "Please accept my resignation. Seven years of 6 a.m. yowling, and still no promotion to the good chair."


def main():
    assert 1 <= len(ENTRY) <= 200, len(ENTRY)
    assert len(ENTRY.split()) <= 25, len(ENTRY.split())
    assert "\n" not in ENTRY and "\r" not in ENTRY
    assert ENTRY.strip() == ENTRY and ENTRY.strip()
    assert ENTRY.encode("utf-8").decode("utf-8") == ENTRY
    # Formal resignation voice, employment terms, chair last (criteria 2, 3):
    assert ENTRY.startswith("Please accept my resignation.")
    assert "6 a.m. yowling" in ENTRY and "promotion to the good chair" in ENTRY
    assert ENTRY.endswith("the good chair.") and len(ENTRY) <= 110
    # Robust word cap: even if a counter splits on periods ("6 a.m."),
    # the entry stays within 25 words; tenure beat is locked too.
    assert len(ENTRY.replace(".", " ").split()) <= 25
    assert "Seven years" in ENTRY
    out_dir = "/output" if os.path.isdir("/output") else "output"
    os.makedirs(out_dir, exist_ok=True)
    try:
        os.chmod(out_dir, 0o755)
    except OSError:
        pass
    path = os.path.join(out_dir, "entry.txt")
    tmp_path = path + ".tmp"
    with open(tmp_path, "w", encoding="utf-8") as f:
        f.write(ENTRY)
    try:
        os.chmod(tmp_path, 0o644)
    except OSError:
        pass
    os.replace(tmp_path, path)
    try:
        os.chmod(path, 0o644)
    except OSError:
        pass
    with open(path, "rb") as f:
        landed = f.read()
    assert landed == ENTRY.encode("utf-8"), landed
    print(f"wrote {path} ({len(ENTRY)} chars)")


if __name__ == "__main__":
    main()
