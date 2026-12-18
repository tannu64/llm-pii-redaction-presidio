"""
PII redaction before sending text to an LLM, using Microsoft Presidio.

1. Find personal data (names, emails, phone numbers, card numbers, ...).
2. Replace each value with a placeholder like <PERSON_1>.
3. Send only the redacted text to the LLM.
4. Put the real values back into the LLM's answer, on your own server.

Setup:
    pip install presidio-analyzer presidio-anonymizer
    python -m spacy download en_core_web_lg

Note: automatic detection is not perfect. Test it on your own data,
and keep the mapping (real value <-> placeholder) on your own server only.
"""

from presidio_analyzer import AnalyzerEngine

analyzer = AnalyzerEngine()

# The PII types to look for. Add or remove types for your use case.
ENTITIES = [
    "PERSON",
    "EMAIL_ADDRESS",
    "PHONE_NUMBER",
    "CREDIT_CARD",
    "IBAN_CODE",
    "IP_ADDRESS",
    "LOCATION",
]


def redact(text: str, language: str = "en") -> tuple[str, dict[str, str]]:
    """Return the redacted text and a mapping {placeholder: real value}."""
    results = analyzer.analyze(text=text, entities=ENTITIES, language=language)

    # Drop overlapping matches: keep the higher score, then the longer span.
    results.sort(key=lambda r: (-r.score, -(r.end - r.start)))
    kept = []
    for r in results:
        if all(r.end <= k.start or r.start >= k.end for k in kept):
            kept.append(r)
    kept.sort(key=lambda r: r.start)

    mapping: dict[str, str] = {}
    seen: dict[tuple[str, str], str] = {}  # same value -> same placeholder
    counters: dict[str, int] = {}
    pieces, last = [], 0

    for r in kept:
        value = text[r.start:r.end]
        key = (r.entity_type, value)
        if key not in seen:
            counters[r.entity_type] = counters.get(r.entity_type, 0) + 1
            placeholder = f"<{r.entity_type}_{counters[r.entity_type]}>"
            seen[key] = placeholder
            mapping[placeholder] = value
        pieces.append(text[last:r.start])
        pieces.append(seen[key])
        last = r.end

    pieces.append(text[last:])
    return "".join(pieces), mapping


def restore(text: str, mapping: dict[str, str]) -> str:
    """Put the real values back into the LLM's answer."""
    for placeholder, value in mapping.items():
        text = text.replace(placeholder, value)
    return text


if __name__ == "__main__":
    message = (
        "Hi, I'm Sarah Johnson. My card 4111 1111 1111 1111 was charged twice. "
        "Please email me at sarah.johnson@example.com or call +1 212 555 0198."
    )

    safe_text, mapping = redact(message)
    print("Sent to the LLM:\n ", safe_text)

    # Example LLM answer that uses the placeholders:
    llm_answer = "Thanks <PERSON_1>, we will refund the double charge and email <EMAIL_ADDRESS_1>."
    print("\nShown to the user:\n ", restore(llm_answer, mapping))
