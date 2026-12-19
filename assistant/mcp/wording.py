"""Small pieces of English the replies are built from, and what a pattern finds in a text."""

import re

NUMBER_WORDS = {2: "two", 3: "three", 4: "four", 5: "five", 6: "six"}


def first_group(pattern: re.Pattern, text: str) -> str:
    """'' where the pattern is not found"""
    found = pattern.search(text)
    return found.group(1) if found else ""


def number_word(number: int) -> str:
    return NUMBER_WORDS.get(number, str(number))


def and_list(items: list[str]) -> str:
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


def with_article(words: str) -> str:
    return ("an " if words[:1].lower() in "aeiou" else "a ") + words
