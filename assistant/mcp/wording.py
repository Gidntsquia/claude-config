"""Small pieces of English the replies are built from."""


def and_list(items: list[str]) -> str:
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


def with_article(words: str) -> str:
    return ("an " if words[:1].lower() in "aeiou" else "a ") + words
