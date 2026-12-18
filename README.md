# LLM PII Redaction with Microsoft Presidio

Remove personal data from text **before** it reaches an LLM (ChatGPT, Claude, Gemini or any other model), then put the real values back into the answer on your own server.

```
Customer message  →  Presidio finds PII  →  placeholders  →  LLM  →  real values restored
```

## Why

Customer messages often contain names, emails, phone numbers and card numbers. Sending them straight to an external AI service creates privacy and GDPR risk. This script makes sure the model sees `<PERSON_1>` instead of "Sarah Johnson", and still gives a useful answer.

## Example

**Original message**

```
Hi, I'm Sarah Johnson. My card 4111 1111 1111 1111 was charged twice.
Please email me at sarah.johnson@example.com or call +1 212 555 0198.
```

**Sent to the LLM**

```
Hi, I'm <PERSON_1>. My card <CREDIT_CARD_1> was charged twice.
Please email me at <EMAIL_ADDRESS_1> or call <PHONE_NUMBER_1>.
```

**LLM answer, after the real values are restored**

```
Thanks Sarah Johnson, we will refund the double charge and email sarah.johnson@example.com.
```

## Setup

```bash
pip install presidio-analyzer presidio-anonymizer
python -m spacy download en_core_web_lg
```

## Usage

```bash
python pii_redact.py
```

Or use it in your own code:

```python
from pii_redact import redact, restore

safe_text, mapping = redact(customer_message)
answer = call_your_llm(safe_text)        # the LLM only sees placeholders
final_answer = restore(answer, mapping)  # real values go back in, on your server
```

## What it detects

`PERSON`, `EMAIL_ADDRESS`, `PHONE_NUMBER`, `CREDIT_CARD`, `IBAN_CODE`, `IP_ADDRESS` and `LOCATION`. Edit the `ENTITIES` list in `pii_redact.py` to add or remove types. Presidio supports many more, including custom ones.

## How it works

1. **Analyze:** Presidio's `AnalyzerEngine` finds PII using NLP (spaCy) and pattern rules.
2. **Replace:** each value gets a placeholder like `<PERSON_1>`. The same value always gets the same placeholder.
3. **Map:** a dictionary `{placeholder: real value}` is kept on your server.
4. **Restore:** after the LLM answers, the placeholders are swapped back to the real values.

## Important notes

- **Detection is not perfect.** Test it on your own data, especially names and non-English text.
- **Keep the mapping private.** It links placeholders to real people. Store it only on your own server, and delete it when it is no longer needed.
- **This lowers risk; it does not replace compliance.** Reversible placeholders are pseudonymization, and pseudonymized data can still count as personal data under GDPR. Talk to your compliance team about your full setup.

## Author

**Tanveer Hussain**: AI Automation Engineer · Python Backend Developer · LLM API Integration

Need PII redaction or AI guardrails built into your product? Contact me on LinkedIn.
