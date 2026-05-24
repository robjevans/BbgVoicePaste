import re
from typing import Optional


_ONES = {
    "zero": 0,
    "oh": 0,
    "o": 0,
    "one": 1,
    "two": 2,
    "three": 3,
    "four": 4,
    "five": 5,
    "six": 6,
    "seven": 7,
    "eight": 8,
    "nine": 9,
}

_TEENS = {
    "ten": 10,
    "eleven": 11,
    "twelve": 12,
    "thirteen": 13,
    "fourteen": 14,
    "fifteen": 15,
    "sixteen": 16,
    "seventeen": 17,
    "eighteen": 18,
    "nineteen": 19,
}

_TENS = {
    "twenty": 20,
    "thirty": 30,
    "forty": 40,
    "fifty": 50,
    "sixty": 60,
    "seventy": 70,
    "eighty": 80,
    "ninety": 90,
}

_NUMBER_WORDS = set(_ONES) | set(_TEENS) | set(_TENS) | {"hundred", "thousand"}
_DIGIT_WORDS = set(_ONES)
_STARTING_WORDS = {"can", "bid", "offer", "done"}


def format_raw_transcript(raw_text: str) -> str:
    """Keep transcript wording intact, only applying explicit dictation commands."""
    if not raw_text:
        return ""

    text = raw_text.replace("\u2019", "'").strip()
    text = re.sub(r"[ \t\r\f\v]+", " ", text)
    text = re.sub(r"\bbeeps\b", "bps", text, flags=re.IGNORECASE)
    text = re.sub(r"\bbeep\b", "bps", text, flags=re.IGNORECASE)
    text = _remove_sentence_period_from_number_only(text)
    return text.strip()


def clean_trading_text(raw_text: str) -> str:
    """Convert spoken trading text into concise Bloomberg-ready message text."""
    if not raw_text:
        return ""

    text = raw_text.replace("’", "'")
    text = text.replace("-", " ")
    text = re.sub(r"[^\w\s.%+'']", " ", text)
    tokens = text.split()

    cleaned: list[str] = []
    i = 0
    while i < len(tokens):
        token = tokens[i]
        lower_token = _normalize_token(token)

        plus_value = _parse_plus(tokens, i)
        if plus_value:
            cleaned.append(plus_value[0])
            i = plus_value[1]
            continue

        decimal_value = _parse_decimal(tokens, i)
        if decimal_value:
            cleaned.append(decimal_value[0])
            i = decimal_value[1]
            continue

        million_value = _parse_million(tokens, i)
        if million_value:
            cleaned.append(million_value[0])
            i = million_value[1]
            continue

        numeric_million_value = _parse_numeric_million(tokens, i)
        if numeric_million_value:
            cleaned.append(numeric_million_value[0])
            i = numeric_million_value[1]
            continue

        numeric_fm_value = _parse_numeric_fm(tokens, i)
        if numeric_fm_value:
            cleaned.append(numeric_fm_value[0])
            i = numeric_fm_value[1]
            continue

        if lower_token in {"percent", "percentage"}:
            if cleaned:
                cleaned[-1] = cleaned[-1] + "%"
            else:
                cleaned.append("%")
            i += 1
            continue

        cleaned.append(_strip_lonely_punctuation(token))
        i += 1

    output = " ".join(cleaned)
    output = re.sub(r"\s+", " ", output).strip()
    output = re.sub(r"\s+%", "%", output)
    output = _fix_spacing(output)
    output = _fix_common_split_contractions(output)
    return _sentence_case(output)


def _parse_plus(tokens: list[str], start: int) -> Optional[tuple[str, int]]:
    if _normalize_token(tokens[start]) != "plus":
        return None
    parsed = _parse_number_phrase(tokens, start + 1)
    if not parsed:
        return None
    return f"+{parsed[0]}", parsed[1]


def _parse_decimal(tokens: list[str], start: int) -> Optional[tuple[str, int]]:
    point_index = start
    while point_index < len(tokens) and _normalize_token(tokens[point_index]) in _NUMBER_WORDS:
        point_index += 1

    if point_index >= len(tokens) or _normalize_token(tokens[point_index]) != "point" or point_index == start:
        return None

    left = _number_value([_normalize_token(token) for token in tokens[start:point_index]])
    if left is None:
        return None

    right_index = point_index + 1
    decimal_digits = []
    while right_index < len(tokens) and _normalize_token(tokens[right_index]) in _DIGIT_WORDS:
        decimal_digits.append(str(_ONES[_normalize_token(tokens[right_index])]))
        right_index += 1

    if not decimal_digits:
        return None

    return f"{left}.{''.join(decimal_digits)}", right_index


def _parse_million(tokens: list[str], start: int) -> Optional[tuple[str, int]]:
    parsed = _parse_number_phrase(tokens, start)
    if not parsed:
        return None
    value, next_index = parsed
    if next_index < len(tokens) and _normalize_token(tokens[next_index]) == "million":
        return f"{value}mm", next_index + 1
    return None


def _parse_numeric_million(tokens: list[str], start: int) -> Optional[tuple[str, int]]:
    if start + 1 >= len(tokens):
        return None
    if _normalize_token(tokens[start + 1]) != "million":
        return None
    value = _normalize_token(tokens[start])
    if not re.fullmatch(r"\d+(?:\.\d+)?", value):
        return None
    return f"{value}mm", start + 2


def _parse_numeric_fm(tokens: list[str], start: int) -> Optional[tuple[str, int]]:
    if start + 1 >= len(tokens):
        return None
    if _normalize_token(tokens[start + 1]) != "fm":
        return None
    value = _normalize_token(tokens[start])
    if not re.fullmatch(r"\d+(?:\.\d+)?", value):
        return None
    return f"{value}mm", start + 2


def _parse_number_phrase(tokens: list[str], start: int) -> Optional[tuple[int, int]]:
    end = start
    while end < len(tokens) and _normalize_token(tokens[end]) in _NUMBER_WORDS:
        end += 1
    if end == start:
        return None

    value = _number_value([_normalize_token(token) for token in tokens[start:end]])
    if value is None:
        return None
    return value, end


def _number_value(words: list[str]) -> Optional[int]:
    if not words:
        return None

    if all(word in _DIGIT_WORDS for word in words) and any(word in {"oh", "o", "zero"} for word in words):
        return int("".join(str(_ONES[word]) for word in words))

    total = 0
    current = 0
    for word in words:
        if word in _ONES:
            current += _ONES[word]
        elif word in _TEENS:
            current += _TEENS[word]
        elif word in _TENS:
            current += _TENS[word]
        elif word == "hundred":
            current = max(current, 1) * 100
        elif word == "thousand":
            total += max(current, 1) * 1000
            current = 0
        else:
            return None
    return total + current


def _normalize_token(token: str) -> str:
    return token.strip(".,!?;:").lower()


def _strip_lonely_punctuation(token: str) -> str:
    return token.strip(";:")


def _fix_spacing(text: str) -> str:
    text = re.sub(r"\s+([.,!?;:])", r"\1", text)
    return text.strip()


def _remove_sentence_period_from_number_only(text: str) -> str:
    if re.fullmatch(r"[+$-]?\d+(?:,\d{3})*(?:\.\d+)?\.", text):
        return text[:-1]
    return text


def _fix_common_split_contractions(text: str) -> str:
    replacements = {
        r"\b[Ii]\s+m\b": "I'm",
        r"\b[Ii]\s+ll\b": "I'll",
        r"\b[Ii]\s+ve\b": "I've",
        r"\b[Ii]\s+d\b": "I'd",
        r"\bwe\s+ll\b": "we'll",
        r"\bWe\s+ll\b": "We'll",
        r"\bwe\s+re\b": "we're",
        r"\bWe\s+re\b": "We're",
        r"\byou\s+ll\b": "you'll",
        r"\bYou\s+ll\b": "You'll",
        r"\bthat\s+s\b": "that's",
        r"\bThat\s+s\b": "That's",
        r"\bit\s+s\b": "it's",
        r"\bIt\s+s\b": "It's",
    }
    for pattern, replacement in replacements.items():
        text = re.sub(pattern, replacement, text)
    return text


def _sentence_case(text: str) -> str:
    if not text:
        return text

    chars = list(text)
    capitalize_next = True
    for index, char in enumerate(chars):
        if char.isalpha() and capitalize_next:
            chars[index] = char.upper()
            capitalize_next = False
        elif char in ".!?" and not _is_decimal_point(chars, index):
            capitalize_next = True
    return "".join(chars)


def _is_decimal_point(chars: list[str], index: int) -> bool:
    return (
        chars[index] == "."
        and index > 0
        and index + 1 < len(chars)
        and chars[index - 1].isdigit()
        and chars[index + 1].isdigit()
    )
