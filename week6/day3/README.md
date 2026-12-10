# Week 6 · Day 3 — Structured extraction, categories and validation

This folder contains the Day 3 exercises: improving category definitions,
adding a new category, demonstrating schema validation, checking absent
information and checking the limits of a stateless conversation.

```
week6/day3/
├── backend/
│   ├── app.py              SupportExtraction schema, prompt, rules, Flask API
│   ├── demo.py             Prints the result of Exercises 1 → 5
│   ├── test_extraction.py  Pytest suite (18 tests)
│   └── requirements.txt
└── REPORT.md               Write-up for each exercise
```

## Run the tests

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install -r requirements.txt
python -m pytest -q             # 18 passed
```

## See the exercises run

```bash
python demo.py
```

It prints the category definitions, the decision for every confusing message,
the Pydantic validation error for Exercise 3 and the clarification decisions for
Exercises 4 and 5.

## Run the API

```bash
python app.py                   # http://127.0.0.1:5002
```

```bash
curl -X POST http://127.0.0.1:5002/extract \
  -H "Content-Type: application/json" \
  -d '{"message":"My package A104 is late."}'
```

Response:

```json
{
  "extraction": { "category": "order_status", "order_id": "A104" },
  "requires_clarification": false,
  "clarification_question": null
}
```

No API key is needed: without `OPENAI_API_KEY` the backend uses a deterministic
offline classifier that follows the same contract. If `OPENAI_API_KEY` is set,
the message is extracted by a real model using the prompt built from
`CATEGORY_DEFINITIONS`.

## Where each responsibility lives

- **Extraction** (`extract_support` + system prompt): decides the `category`
  and reads the `order_id` that appears in the message.
- **Validation** (`SupportExtraction`, `extra="forbid"`): guarantees the object
  only contains known keys with valid values.
- **Clarification** (`needs_clarification`, `clarification_question`): plain
  application rules decide whether the extracted data is complete enough.

See `REPORT.md` for the full answers.
