#!/usr/bin/env python3
"""The Cat's One-Line Resignation — in-window rebuild.

Gate, per PREP.md: the program writes /output/entry.txt
as UTF-8 text of 1-200 characters AND at most 25 words.
The entry is a single line in which a house cat formally
resigns its job of living with its human, treating
feeding, litter and dawn yowling as terms of employment.
Both caps are tight enough that the joke has to land in
one breath, so brevity itself is part of the craft.

Judge criteria, in priority order:

  C1  Funniest on first read. The punchline must land
      immediately, ideally on the final words, with no
      setup clause stealing its force.
  C2  Most relatable. The grievance should be a real
      cat-owner experience — the terms of employment
      every owner recognises from daily life.
  C3  Most original, in a formal-resignation voice.
      Proper letter form ("Please accept my
      resignation") colliding with a feline grievance
      is where the originality lives.

Candidate adjudication:

  * Standards draft — "Please accept my resignation.
    The litter box was not cleaned, the bowl was
    half-full, and I have standards." The formal
    voice is right (C3) and the terms are relatable
    (C2), but three stacked clauses diffuse the
    punchline instead of landing one beat (C1 fails
    on diffusion).
  * Quit draft — "Effective immediately, I quit. My
    6 a.m. wake-up calls were unappreciated and my
    naps were interrupted." Relatable grievances (C2),
    yet "I quit" plus two complaints reads as a
    complaint rather than a formal resignation with
    a twist, so it weakens both the formality and
    the surprise (C1 and C3 weaken).
  * Promotion draft — "Please accept my resignation.
    Seven years of 6 a.m. yowling, and still no
    promotion to the good chair." The formal opening
    sets the letter form (C3), seven years of 6 a.m.
    yowling is every owner's lived term of employment
    (C2), and the denied promotion to the good chair
    is one concrete, original grievance that lands
    exactly on the last words (C1).

Winner: the promotion draft, preserved verbatim.
Seven years of dawn service without promotion is the
resignation every cat owner recognises, delivered in
proper letter form, at 102 characters and 18 words —
comfortably inside both caps, with a self-imposed
brevity ceiling keeping it there.

Rebuild structure: both gate caps, the brevity ceiling
and the tenure beat are named constants; a single
validate() helper enforces gate, voice and punchline
placement; main() runs it before writing and again on
the decoded read-back. The write is atomic (temp file,
fsync, os.replace) with 0644/0755 permissions and an
exact byte comparison afterwards.
"""

import os
import tempfile

# ---------------------------------------------------------------------------
# Gate constants (PREP.md: 1-200 chars AND at most 25 words, one line)
# ---------------------------------------------------------------------------
MIN_CHARS = 1
MAX_CHARS = 200
MAX_WORDS = 25
EXPECTED_CHAR_COUNT = 102
EXPECTED_WORD_COUNT = 18
BREVITY_CEILING_CHARS = 110

# Voice and grievance anchors (criteria C2 and C3)
FORMAL_OPENING = "Please accept my resignation."
TENURE_PHRASE = "Seven years"
DAWN_SERVICE_PHRASE = "6 a.m. yowling"
PROMOTION_PHRASE = "promotion to the good chair"
FINAL_WORDS = "the good chair."

ENTRY = "Please accept my resignation. Seven years of 6 a.m. yowling, and still no promotion to the good chair."


def _word_count(text):
    """Count words by whitespace splitting, as the gate does."""
    return len(text.split())


def _period_split_word_count(text):
    """Count words if a stricter counter also splits on periods.

    "6 a.m." carries abbreviation periods; even under a
    counter that treats those as separators the entry
    must stay within the 25-word cap, so validate()
    checks this harsher count too.
    """
    return len(text.replace(".", " ").split())


def _check_gate_caps(text):
    """Assert both caps, the exact counts, and single-line shape."""
    assert MIN_CHARS <= len(text) <= MAX_CHARS, len(text)
    assert len(text) == EXPECTED_CHAR_COUNT, len(text)
    assert _word_count(text) <= MAX_WORDS, _word_count(text)
    assert _word_count(text) == EXPECTED_WORD_COUNT
    assert _period_split_word_count(text) <= MAX_WORDS
    assert len(text) <= BREVITY_CEILING_CHARS
    assert "\n" not in text and "\r" not in text
    assert text.strip() == text and text.strip()
    assert text.encode("utf-8").decode("utf-8") == text


def _check_voice_and_beats(text):
    """Assert the formal voice, the tenure beat, and the chair ending."""
    # C3: proper resignation-letter form from the first words.
    assert text.startswith(FORMAL_OPENING), text
    # C2: long service plus the dawn term every owner lives with.
    assert TENURE_PHRASE in text
    assert DAWN_SERVICE_PHRASE in text
    # C1: the denied promotion is the grievance, and it closes.
    assert PROMOTION_PHRASE in text
    assert text.endswith(FINAL_WORDS), text
    # Order lock: tenure and dawn service precede the promotion,
    # so the joke builds tenure -> grievance -> punchline.
    assert text.index(TENURE_PHRASE) < text.index(DAWN_SERVICE_PHRASE)
    assert text.index(DAWN_SERVICE_PHRASE) < text.index(PROMOTION_PHRASE)

    # Punchline-finality lock (C1): the chair must be the very
    # last thing the reader meets — exactly two sentences, the
    # resignation and the grievance, with "still no" carrying
    # the denied-promotion sting immediately before the chair.
    # Any trailing clause after the chair would blunt the beat.
    # (". " occurs twice: the sentence break plus "a.m. yowling".)
    assert text.count(". ") == 2, text
    assert "still no promotion" in text
    assert text.rindex("chair") > text.index("still no")


def validate(text):
    """Enforce the full gate and criteria contract on *text*.

    Invoked on the in-memory entry before writing and on
    the decoded read-back after writing; both must pass.
    """
    _check_gate_caps(text)
    _check_voice_and_beats(text)
    return text


def _resolve_output_dir():
    """Prefer the scorer's /output; fall back to ./output locally."""
    if os.path.isdir("/output"):
        return "/output"
    return "output"


def _chmod_quietly(path, mode):
    """Best-effort chmod that never aborts the write on failure."""
    try:
        os.chmod(path, mode)
    except OSError:
        pass


def write_entry_atomically(text):
    """Write *text* to entry.txt atomically and verify the result.

    The bytes go to a temp file in the destination
    directory, are flushed and fsynced, chmodded 0644,
    and moved onto entry.txt with os.replace; the
    directory is chmodded 0755. Afterwards the file is
    read back as bytes, compared exactly with the
    expected UTF-8 encoding, decoded, and validated a
    second time so a damaged write cannot slip through.
    """
    out_dir = _resolve_output_dir()
    os.makedirs(out_dir, exist_ok=True)
    _chmod_quietly(out_dir, 0o755)

    final_path = os.path.join(out_dir, "entry.txt")
    expected_bytes = text.encode("utf-8")

    fd, tmp_path = tempfile.mkstemp(
        dir=out_dir, prefix=".entry-", suffix=".tmp"
    )
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(expected_bytes)
            handle.flush()
            os.fsync(handle.fileno())
        _chmod_quietly(tmp_path, 0o644)
        os.replace(tmp_path, final_path)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise
    _chmod_quietly(final_path, 0o644)

    with open(final_path, "rb") as handle:
        landed_bytes = handle.read()
    assert landed_bytes == expected_bytes, landed_bytes
    validate(landed_bytes.decode("utf-8"))
    return final_path


def main():
    """Validate the resignation, write it, and report counts."""
    validate(ENTRY)
    written_path = write_entry_atomically(ENTRY)
    print(
        f"wrote {written_path} "
        f"({len(ENTRY)} chars, {_word_count(ENTRY)} words)"
    )


if __name__ == "__main__":
    main()
