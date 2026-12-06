import json
import re

import ollama

LLM_MODEL = "qwen3.8:27b"

BASE_PROMPT = """
You are an expert search relevance annotator for Wayfair, an online home furnishings store.
Rate how relevant the product is to the customer's search query.

Identify what product the customer wants (the target) and any requirements (material, size, style, color, audience, features).
- Exact: right product, all requirements met.
- Partial: right product, but one or more requirements not met.
- Irrelevant: not the product the customer wants.
Ignore misspellings.

Examples:
"wicker outdoor bar" / "Mcdaniel Home Bar" (wicker, outdoor) -> Exact
"kids chair" / "Big Joe Hug Standard Bean Bag Chair" -> Partial (a chair, but not for kids)
"salon chair" / "Anette Salon Anti-Fatigue Mat" -> Irrelevant (a mat, not a chair)
"""

LABEL_ONLY = "\nRespond with exactly one word: Exact, Partial, or Irrelevant.\n/no_think\n"
WITH_REASON = ('\nRespond only with JSON: {"relevance": "Exact|Partial|Irrelevant", '
               '"reason": "one short sentence"}\n/no_think\n')

def make_user_prompt(query, doc_title):
    """Build the user message for one query/product pair."""
    return f"User Query: {query}\n\nDocument title:\n{doc_title}\n\nBased on the above, provide a relevance judgment."


def evaluate(query, doc_id, doc_title, reasoning=False):
    """Ask the LLM to judge one query/product pair.

    reasoning=False: returns the label (Exact, Partial, Irrelevant) or None.
    reasoning=True:  returns (label, reason).
    """
    system_prompt = BASE_PROMPT + (WITH_REASON if reasoning else LABEL_ONLY)
    try:
        response = ollama.chat(
            model=LLM_MODEL,
            messages=[{"role": "system", "content": system_prompt},
                      {"role": "user", "content": make_user_prompt(query, doc_title)}],
            options={"temperature": 0},
        )
        text = re.sub(r"<think>.*?</think>", "", response["message"]["content"], flags=re.DOTALL)

        if reasoning:
            out = json.loads(re.search(r"\{.*\}", text, flags=re.DOTALL).group())
            return out.get("relevance"), out.get("reason")

        for label in ["Exact", "Partial", "Irrelevant"]:
            if label.lower() in text.lower():
                return label
        print(f"No label for query '{query}', doc {doc_id}: {text!r}")
        return None

    except Exception as e:
        print(f"Error on query '{query}', doc {doc_id}: {e}")
        return (None, None) if reasoning else None