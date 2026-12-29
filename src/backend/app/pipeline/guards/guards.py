
from typing import Any


def require_dict(data: Any, name: str) -> dict:
    if not isinstance(data, dict):
        raise ValueError(
            f"{name} must be a dictionary, got {type(data).__name__}"
        )

    return data


def require_list(data: Any, name: str) -> list:
    if not isinstance(data, list):
        raise ValueError(
            f"{name} must be a list, got {type(data).__name__}"
        )

    return data


def require_text(data: Any, name: str) -> str:
    if not isinstance(data, str) or not data.strip():
        raise ValueError(f"{name} must be a non-empty string")

    return data.strip()


def get_structured_output(data: dict, name: str) -> dict:
    output = data.get("structured_output")

    if output is None:
        raise ValueError(f"{name}: Structured output is unavailable")

    return require_dict(output, f"{name}.structured_output")


def validate_words(data: Any) -> list[str]:
    words = require_list(data, "words")

    validated = []

    for index, item in enumerate(words):
        item = require_dict(item, f"words[{index}]")

        word = require_text(
            item.get("word"),
            f"words[{index}].word"
        )

        if word not in validated:
            validated.append(word)

    if not validated:
        raise ValueError("Word extraction returned no valid words")

    return validated


def validate_vocab_results(
    data: Any,
    requested_words: list[str]
) -> tuple[list[tuple[str, str]], list[str]]:

    results = require_list(data, "vocabulary results")

    valid = []
    failed = []

    for index, item in enumerate(results):

        try:
            item = require_dict(item, f"results[{index}]")

            word = require_text(
                item.get("word"),
                f"results[{index}].word"
            )

            if word not in requested_words:
                raise ValueError(f"Unexpected word: {word}")

            output = get_structured_output(
                item,
                f"results[{index}]"
            )

            meaning = require_text(
                output.get("simple_explanation"),
                f"results[{index}].simple_explanation"
            )

            valid.append((word, meaning))

        except (ValueError, TypeError) as error:
            failed.append(str(error))

    if not valid:
        raise ValueError(
            f"No valid vocabulary results. Errors: {failed}"
        )

    return valid, failed
