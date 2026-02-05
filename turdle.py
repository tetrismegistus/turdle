#!/usr/bin/env python3
from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Set, Tuple


def load_words(path: str) -> List[str]:
    with open(path, "r", encoding="utf-8") as f:
        return [line.strip().lower() for line in f if line.strip()]


def parse_rules(tokens: List[str]) -> Tuple[Dict[int, str], Dict[str, Set[int]], Set[str]]:
    """
    Grammar (1-based positions):
      - Green:  a3g  => letter 'a' is green at position 3
      - Yellow: b4y  => letter 'b' is present, but NOT at position 4
      - Gray:   c    => letter 'c' not present anywhere

    Notes:
      - Positions are converted to 0-based internally.
      - Single-letter tokens are treated as gray.
    """
    greens: Dict[int, str] = {}
    yellows: Dict[str, Set[int]] = {}
    grays: Set[str] = set()

    for tok in tokens:
        tok = tok.lower().strip()
        if not tok:
            continue

        # a3g or a3y
        if len(tok) == 3 and tok[0].isalpha() and tok[1].isdigit() and tok[2] in ("g", "y"):
            letter = tok[0]
            pos0 = int(tok[1]) - 1
            if pos0 < 0:
                raise ValueError(f"Invalid position in rule: {tok}")

            if tok[2] == "g":
                greens[pos0] = letter
            else:
                yellows.setdefault(letter, set()).add(pos0)

        # gray
        elif len(tok) == 1 and tok[0].isalpha():
            grays.add(tok[0])

        else:
            raise ValueError(f"Unrecognized rule token: {tok}")

    return greens, yellows, grays


def word_matches(
    word: str,
    greens: Dict[int, str],
    yellows: Dict[str, Set[int]],
    grays: Set[str],
) -> bool:
    # greens: exact match
    for pos0, letter in greens.items():
        if pos0 >= len(word) or word[pos0] != letter:
            return False

    # yellows: must appear somewhere NOT in forbidden positions
    for letter, bad_positions in yellows.items():
        ok_elsewhere = any(
            i not in bad_positions and ch == letter
            for i, ch in enumerate(word)
        )
        if not ok_elsewhere:
            return False

    # grays: must not appear anywhere
    for letter in grays:
        if letter in word:
            return False

    return True


def filter_words(
    words: List[str],
    greens: Dict[int, str],
    yellows: Dict[str, Set[int]],
    grays: Set[str],
) -> List[str]:
    return [w for w in words if word_matches(w, greens, yellows, grays)]


def main() -> None:
    words = load_words("words.txt")
    rule_tokens: List[str] = []

    print("Wordle helper")
    print("Rules:")
    print("  Green:  a3g  (a is green at position 3)")
    print("  Yellow: b4y  (b is in the word, but NOT at position 4)")
    print("  Gray:   c    (c is not in the word)")
    print("Enter rules separated by spaces. Type 'quit' to exit.\n")

    while True:
        print(f"{len(words)} candidates left.")
        if words:
            print("Some:", ", ".join(words[:20]) + ("..." if len(words) > 20 else ""))
        else:
            print("Some: (none)")

        line = input("Enter rules (or 'quit'): ").strip().lower()
        if line == "quit":
            break
        if not line:
            print()
            continue

        rule_tokens.extend(line.split())
        greens, yellows, grays = parse_rules(rule_tokens)
        words = filter_words(words, greens, yellows, grays)
        print()

    print("bye")


if __name__ == "__main__":
    main()
