"""Pronunciation hints for Voxtral TTS: a per-campaign word -> phonemes list.

Voxtral's ``phoneme_hints`` maps a word of the input, case-sensitive, to the list
of phonemes to say it with. Only the phonemes below are accepted: one unknown
phoneme makes Mistral reject the whole request (HTTP 422). Hints are kept in the
campaign's shared config so every player hears the same names.
"""

import html
import json
import logging
import os
import re

log = logging.getLogger(__name__)

# Phonemes Voxtral accepts (docs.mistral.ai, "Custom pronunciation"). Diphthongs,
# affricates and nasal vowels are one phoneme each; stress and length marks are not accepted.
ACCEPTED_PHONEMES = frozenset(
    "a e i o u y æ ɐ ɑ ɔ ə ɚ ɛ ɜ ɪ ʊ ʌ ʏ ø œ "
    "ɑ̃ ɔ̃ ɛ̃ œ̃ "
    "aɪ aʊ eɪ oʊ ɔɪ ɔʏ "
    "b d dʒ f g h j k l m n p pf q r s t ts tʃ v w x z ð ŋ ɖ ɟʝ ɣ ɥ ɦ ɬ ɱ ɲ ɳ ɹ ɾ ʀ ʁ ʃ ʈ ʋ ʎ ʒ ʔ ʝ β θ".split()
)

# Common IPA spellings mapped to the accepted inventory
_PHONE_ALIASES = {"ɡ": "g", "ʤ": "dʒ", "ʧ": "tʃ", "ʦ": "ts", "ɝ": "ɚ", "ɒ": "ɔ", "ɫ": "l", "ɘ": "ə", "ɵ": "ə"}

_LANGUAGE_NAMES = {
    "en": "English",
    "fr": "French",
    "de": "German",
    "es": "Spanish",
    "it": "Italian",
    "nl": "Dutch",
    "pt": "Portuguese",
}


def normalize_phone(phone: str) -> str:
    """Bring an IPA phone to the form Voxtral accepts.

    Drops stress, length and syllable marks and maps common variants (IPA ``ɡ``,
    ligatures) to the accepted spelling.

    Args:
        phone: One phone as written by a person or a model.

    Returns:
        The normalized phone, possibly not in ``ACCEPTED_PHONEMES``.
    """
    phone = re.sub(r"[ˈˌː.ˑ'‿/\[\]]", "", phone.strip())
    return _PHONE_ALIASES.get(phone, phone)


def parse_hints_text(text: str) -> tuple[dict[str, list[str]], list[str]]:
    """Parse the Settings list, one ``word = p h o n e s`` line per word.

    Args:
        text: The text typed in Settings.

    Returns:
        ``(hints, errors)``: the valid hints, and a short description of each bad line.
    """
    hints, errors = {}, []
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        word, sep, phones_text = line.partition("=")
        word = word.strip()
        if not sep or not word or " " in word:
            errors.append(line)
            continue
        phones = [normalize_phone(p) for p in phones_text.split()]
        phones = [p for p in phones if p]
        unknown = [p for p in phones if p not in ACCEPTED_PHONEMES]
        if not phones or unknown:
            errors.append(f"{word} ({' '.join(unknown)})" if unknown else word)
            continue
        hints[word] = phones
    return hints, errors


def format_hints(hints: dict[str, list[str]]) -> str:
    """Write hints as the Settings list, sorted by word."""
    return "\n".join(
        f"{word} = {' '.join(phones)}" for word, phones in sorted(hints.items(), key=lambda h: h[0].lower())
    )


def hints_for_text(hints: dict[str, list[str]], text: str) -> dict[str, list[str]]:
    """Pick the hints for the words that occur in ``text``.

    Keys are case-sensitive for Voxtral, so a hint also applies to the capitalized and
    lower-case forms of its word, sent under the form found in the text.

    Args:
        hints: All the campaign's hints.
        text: The text about to be read.

    Returns:
        The hints to send with this text.
    """
    found = {}
    for word, phones in hints.items():
        for form in {word, word.capitalize(), word.lower()}:
            if re.search(rf"(?<!\w){re.escape(form)}(?!\w)", text):
                found[form] = phones
    return found


def _html_to_text(markup: str) -> str:
    """Strip HTML to plain text."""
    text = re.sub(r"(?i)<br\s*/?>|</(?:p|div|h[1-6]|li)>", "\n", markup)
    return html.unescape(re.sub(r"<[^>]+>", " ", text))


def campaign_text(paths: list[str], max_chars: int = 40000) -> str:
    """Read the campaign files that name its people and places.

    Args:
        paths: HTML files, e.g. the quest log and the journal.
        max_chars: Characters kept per file, from its end (the most recent sessions).

    Returns:
        The files' plain text.
    """
    parts = []
    for path in paths:
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                parts.append(_html_to_text(f.read())[-max_chars:])
    return "\n\n".join(parts)


def suggest_hints(backend, text: str, language: str, known: dict[str, list[str]]) -> dict[str, list[str]]:
    """Ask the AI backend for the words a TTS voice would likely mispronounce.

    Args:
        backend: A summarizer backend (``complete(system, user, temperature, max_tokens)``).
        text: Campaign text to look for words in.
        language: App language code: the language the narrator speaks.
        known: Hints already defined, not to be suggested again.

    Returns:
        New valid hints; suggestions with unknown phonemes are dropped.

    Raises:
        ValueError: If the answer holds no JSON object.
    """
    lang_name = _LANGUAGE_NAMES.get(language or "en", "English")
    system = (
        "You are a phonetician helping a text-to-speech voice narrate a Dungeons & Dragons campaign. "
        "Answer with one JSON object and nothing else."
    )
    user = (
        f"The narrator reads {lang_name} text that contains English game terms and invented proper nouns "
        f"(characters, places, gods, monsters, items). List the words from the text below that a {lang_name} "
        f"voice is likely to mispronounce, and how a {lang_name}-speaking Dungeon Master would say them at the "
        "table: English terms with their English pronunciation, invented names as they are usually said.\n\n"
        "Rules:\n"
        "- One single word per key, spelled and capitalized exactly as in the text (no spaces: split "
        "multi-word terms into words, and skip ordinary words the voice reads correctly).\n"
        "- The value is the list of phonemes, one phoneme per string, using ONLY these: "
        f"{' '.join(sorted(ACCEPTED_PHONEMES))}\n"
        "- Diphthongs (aɪ, eɪ, oʊ...), affricates (tʃ, dʒ) and nasal vowels (ɛ̃...) are one string. "
        "No stress marks, no length marks, plain g.\n"
        "- At most 60 words, the most frequent first. "
        f"Skip these, already done: {', '.join(sorted(known)) or 'none'}.\n"
        'Example: {"Waterdeep": ["w", "ɔ", "t", "ə", "r", "d", "i", "p"], "Throw": ["θ", "r", "oʊ"]}\n\n'
        f"Text:\n{text}"
    )
    answer = backend.complete(system, user, temperature=0.2, max_tokens=4000)
    match = re.search(r"\{.*\}", answer, re.DOTALL)
    if not match:
        raise ValueError("no JSON object in the answer")
    data = json.loads(match.group(0))
    hints = {}
    for word, phones in data.items():
        if not isinstance(phones, list) or not isinstance(word, str) or not word.strip() or " " in word.strip():
            continue
        phones = [normalize_phone(str(p)) for p in phones]
        phones = [p for p in phones if p]
        if phones and all(p in ACCEPTED_PHONEMES for p in phones) and word.strip() not in known:
            hints[word.strip()] = phones
        else:
            log.info("Dropped pronunciation suggestion %s: %s", word, phones)
    return hints
