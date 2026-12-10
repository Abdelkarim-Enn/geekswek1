"""Run all five Week 6 Day 3 exercises and print the results.

    python demo.py
"""

from typing import get_args

from pydantic import ValidationError

from app import (
    BEFORE_CATEGORY_DEFINITIONS,
    CATEGORY_DEFINITIONS,
    Category,
    SupportExtraction,
    build_extraction_prompt,
    clarification_question,
    extract_support,
    needs_clarification,
)


def show(message: str, improved: bool = True) -> None:
    extraction = extract_support(message, improved=improved)
    print(f"  message     : {message!r}  (improved={improved})")
    print(f"  category    : {extraction.category}")
    print(f"  order_id    : {extraction.order_id}")
    print(f"  clarify?    : {needs_clarification(extraction)}")
    print(f"  question    : {clarification_question(extraction)}")
    print()


def exercise_1() -> None:
    print("Exercise 1 â€” Improve category definitions")
    print("Confusing messages:")
    for message in (
        "Can I return an order that is still being delivered?",
        "My refund has not arrived.",
    ):
        print(f"  - {message}")
    print()
    print("Before definitions:")
    for name, definition in BEFORE_CATEGORY_DEFINITIONS.items():
        print(f"  {name}: {definition}")
    print()
    print("After definitions:")
    for name, definition in CATEGORY_DEFINITIONS.items():
        print(f"  {name}: {definition}")
    print()
    print("Decision with the before prompt:")
    show("Can I return an order that is still being delivered?", improved=False)
    print("Decision with the improved prompt:")
    show("Can I return an order that is still being delivered?", improved=True)
    show("My refund has not arrived.", improved=True)


def exercise_2() -> None:
    print("Exercise 2 â€” Add payment_issue")
    print("Schema / prompt / rules all agree on payment_issue:")
    print("  Literal categories:", list(get_args(Category)))
    print("  prompt contains payment_issue:", "payment_issue" in build_extraction_prompt())
    print()
    for message in (
        "I was charged twice for order A104.",
        "My card was declined when I tried to pay.",
        "My refund has not arrived.",
    ):
        show(message)


def exercise_3() -> None:
    print("Exercise 3 â€” Demonstrate validation")
    try:
        SupportExtraction.model_validate(
            {
                "category": "order_status",
                "order_id": "A104",
                "approved": True,
            }
        )
    except ValidationError as error:
        print(error)
        print()
        print("The 'approved' key is not declared on SupportExtraction.")
        print("With extra='forbid', Pydantic rejects it (extra_forbidden).")
    print()


def exercise_4() -> None:
    print("Exercise 4 â€” Check absent information")
    show("Where is my package?")
    show("Where is order A104?")
    print("  The LLM extracts category/order_id; the application rule")
    print("  needs_clarification() decides whether to ask a question.")
    print()


def exercise_5() -> None:
    print("Exercise 5 â€” Check conversation limits")
    show("My package is late.")
    show("A104")
    show("My package A104 is late.")


if __name__ == "__main__":
    exercise_1()
    exercise_2()
    exercise_3()
    exercise_4()
    exercise_5()
