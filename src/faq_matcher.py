"""FAQ Matching with Semantic Similarity.

A lightweight, offline NLP matcher for university FAQs. It combines text
normalisation, stop-word removal, simple stemming, synonym/concept expansion,
TF-IDF weighting and cosine similarity.

This is intentionally *semantic-style* matching for a classroom project: it
understands common alternative words through a small concept dictionary, but
it is not a large neural embedding model.
"""

from __future__ import annotations

import argparse
import json
import math
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


DEFAULT_THRESHOLD = 0.18
DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "faqs.json"

STOP_WORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "can", "could", "do",
    "does", "for", "from", "get", "give", "how", "i", "if", "in", "is",
    "it", "me", "my", "of", "on", "or", "please", "should", "tell", "the",
    "there", "this", "to", "want", "what", "when", "where", "which", "who",
    "why", "will", "with", "you", "your",
}

# Alternative words are mapped to one shared concept token.  This is the small
# semantic bridge that lets "How can I get admission?" match "What is the
# admission process?" even though the wording is different.
CONCEPTS = {
    "admission": {"admission", "admit", "admitted", "apply", "application", "enroll", "enrollment", "join", "joining"},
    "fee": {"fee", "fees", "tuition", "payment", "pay", "paid", "charges", "cost", "challan"},
    "deadline": {"deadline", "due", "last", "date"},
    "exam": {"exam", "examination", "paper", "test"},
    "hostel": {"hostel", "dormitory", "accommodation", "residence", "room"},
    "library": {"library", "book", "books", "borrow", "issue", "issued"},
    "transport": {"transport", "bus", "shuttle", "route"},
    "scholarship": {"scholarship", "financial", "aid", "concession", "discount", "merit"},
    "password": {"password", "login", "sign", "account", "portal"},
    "wifi": {"wifi", "internet", "network"},
    "document": {"document", "documents", "certificate", "certificates", "papers", "files"},
    "course": {"course", "courses", "subject", "subjects", "class", "classes"},
    "result": {"result", "marks", "grade", "grades", "transcript"},
    "schedule": {"schedule", "timetable", "timing", "timings", "time"},
}

WORD_TO_CONCEPT = {
    word: concept for concept, words in CONCEPTS.items() for word in words
}


def stem(word: str) -> str:
    """Very small suffix stemmer; enough for regular English variants."""
    if len(word) > 5 and word.endswith("ies"):
        return word[:-3] + "y"
    for suffix in ("ing", "edly", "ed", "es", "s"):
        if len(word) > len(suffix) + 3 and word.endswith(suffix):
            return word[: -len(suffix)]
    return word


def tokenize(text: str) -> list[str]:
    """Normalise text and expand useful words to shared concept tokens."""
    words = re.findall(r"[a-z0-9]+", text.lower().replace("wi-fi", "wifi"))
    tokens: list[str] = []
    for raw in words:
        if raw in STOP_WORDS:
            continue
        word = stem(raw)
        if word in STOP_WORDS:
            continue
        tokens.append(word)
        concept = WORD_TO_CONCEPT.get(raw) or WORD_TO_CONCEPT.get(word)
        if concept:
            tokens.append(f"concept:{concept}")
    return tokens


@dataclass(frozen=True)
class FAQ:
    id: int
    category: str
    question: str
    answer: str
    keywords: tuple[str, ...] = ()

    @property
    def document_text(self) -> str:
        # The question is repeated once so its main wording has a little more
        # weight than supporting keywords/category text.
        return " ".join([self.question, self.question, self.category, *self.keywords])


@dataclass(frozen=True)
class Match:
    faq: FAQ
    score: float
    matched_terms: tuple[str, ...]

    @property
    def percentage(self) -> float:
        return round(self.score * 100, 1)


class FAQMatcher:
    """TF-IDF + cosine-similarity matcher over a fixed FAQ collection."""

    def __init__(self, faqs: Iterable[FAQ], threshold: float = DEFAULT_THRESHOLD):
        self.faqs = list(faqs)
        if not self.faqs:
            raise ValueError("At least one FAQ is required.")
        self._base_faqs = list(self.faqs)
        self.threshold = threshold
        self._rebuild_index()

    def _rebuild_index(self) -> None:
        """Rebuild TF-IDF data after FAQs are added, edited or removed."""
        self._document_tokens = [tokenize(faq.document_text) for faq in self.faqs]
        self._idf = self._build_idf(self._document_tokens)
        self._document_vectors = [self._vectorize(tokens) for tokens in self._document_tokens]

    def add_faq(
        self,
        category: str,
        question: str,
        answer: str,
        keywords: Iterable[str] = (),
    ) -> FAQ:
        """Validate and add an FAQ, making it searchable immediately."""
        category, question, answer = category.strip(), question.strip(), answer.strip()
        if not category or not question or not answer:
            raise ValueError("Category, question and answer are required.")
        next_id = max((faq.id for faq in self.faqs), default=0) + 1
        faq = FAQ(
            id=next_id,
            category=category,
            question=question,
            answer=answer,
            keywords=tuple(keyword.strip() for keyword in keywords if keyword.strip()),
        )
        self.faqs.append(faq)
        self._rebuild_index()
        return faq

    def update_faq(
        self,
        faq_id: int,
        category: str,
        question: str,
        answer: str,
        keywords: Iterable[str] = (),
    ) -> FAQ:
        """Replace an FAQ by ID and rebuild the search index."""
        category, question, answer = category.strip(), question.strip(), answer.strip()
        if not category or not question or not answer:
            raise ValueError("Category, question and answer are required.")
        for index, faq in enumerate(self.faqs):
            if faq.id == faq_id:
                updated = FAQ(
                    id=faq_id,
                    category=category,
                    question=question,
                    answer=answer,
                    keywords=tuple(
                        keyword.strip() for keyword in keywords if keyword.strip()
                    ),
                )
                self.faqs[index] = updated
                self._rebuild_index()
                return updated
        raise KeyError(f"No FAQ with id {faq_id}.")

    def remove_faq(self, faq_id: int) -> FAQ:
        """Remove an FAQ by ID and rebuild the search index."""
        for index, faq in enumerate(self.faqs):
            if faq.id == faq_id:
                removed = self.faqs.pop(index)
                if not self.faqs:
                    self.faqs.append(removed)
                    raise ValueError("At least one FAQ is required.")
                self._rebuild_index()
                return removed
        raise KeyError(f"No FAQ with id {faq_id}.")

    def reset_to_base(self) -> None:
        """Remove runtime additions/changes and restore the original FAQ set."""
        self.faqs = list(self._base_faqs)
        self._rebuild_index()

    @classmethod
    def from_json(cls, path: Path = DATA_PATH, threshold: float = DEFAULT_THRESHOLD) -> "FAQMatcher":
        payload = json.loads(path.read_text(encoding="utf-8"))
        faqs = [
            FAQ(
                id=int(item["id"]),
                category=item["category"],
                question=item["question"],
                answer=item["answer"],
                keywords=tuple(item.get("keywords", [])),
            )
            for item in payload["faqs"]
        ]
        return cls(faqs, threshold=threshold)

    @staticmethod
    def _build_idf(documents: list[list[str]]) -> dict[str, float]:
        document_frequency: Counter[str] = Counter()
        for tokens in documents:
            document_frequency.update(set(tokens))
        total = len(documents)
        return {
            term: math.log((1 + total) / (1 + frequency)) + 1.0
            for term, frequency in document_frequency.items()
        }

    def _vectorize(self, tokens: list[str]) -> dict[str, float]:
        counts = Counter(tokens)
        vector = {
            term: (1.0 + math.log(count)) * self._idf.get(term, math.log(1 + len(self.faqs)) + 1.0)
            for term, count in counts.items()
        }
        norm = math.sqrt(sum(value * value for value in vector.values()))
        if norm == 0:
            return {}
        return {term: value / norm for term, value in vector.items()}

    @staticmethod
    def _cosine(left: dict[str, float], right: dict[str, float]) -> float:
        if not left or not right:
            return 0.0
        smaller, larger = (left, right) if len(left) <= len(right) else (right, left)
        return sum(value * larger.get(term, 0.0) for term, value in smaller.items())

    def search(self, query: str, top_k: int = 3) -> list[Match]:
        """Return the top FAQ matches, best first.

        Raises ValueError for an empty/whitespace-only query so callers can
        show a clear validation message instead of a meaningless result.
        """
        if not query or not query.strip():
            raise ValueError("Please enter a question first.")
        query_tokens = tokenize(query)
        if not query_tokens:
            raise ValueError("Please enter a question with meaningful words.")
        query_vector = self._vectorize(query_tokens)
        query_terms = set(query_tokens)

        matches: list[Match] = []
        for faq, document_tokens, document_vector in zip(
            self.faqs, self._document_tokens, self._document_vectors
        ):
            score = self._cosine(query_vector, document_vector)
            shared = sorted(query_terms.intersection(document_tokens))
            # Show concepts in friendly form: concept:admission -> admission.
            friendly = tuple(
                dict.fromkeys(term.removeprefix("concept:") for term in shared)
            )
            matches.append(Match(faq=faq, score=score, matched_terms=friendly))

        matches.sort(key=lambda match: (-match.score, match.faq.id))
        return matches[: max(1, top_k)]

    def best_match(self, query: str) -> Match | None:
        """Return the best match only when it reaches the confidence threshold."""
        best = self.search(query, top_k=1)[0]
        return best if best.score >= self.threshold else None


def format_matches(query: str, matches: list[Match], threshold: float) -> str:
    lines = [f"Question: {query}"]
    if not matches or matches[0].score < threshold:
        lines.append("No confident FAQ match found. Please contact the relevant university office.")
        if matches:
            lines.append(f"Closest FAQ was only {matches[0].percentage:.1f}% similar.")
        return "\n".join(lines)

    best = matches[0]
    lines.extend(
        [
            f"Best match ({best.percentage:.1f}%): {best.faq.question}",
            f"Category: {best.faq.category}",
            f"Answer: {best.faq.answer}",
            f"Matched terms: {', '.join(best.matched_terms) or 'semantic concept overlap'}",
            "",
            "Top matches:",
        ]
    )
    for index, match in enumerate(matches, start=1):
        lines.append(f"{index}. {match.percentage:.1f}% — [{match.faq.category}] {match.faq.question}")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Match a student question to the closest university FAQ.")
    parser.add_argument("question", nargs="*", help="Question to match. Omit for interactive mode.")
    parser.add_argument("--top", type=int, default=3, help="Number of matches to show (default: 3).")
    args = parser.parse_args()

    matcher = FAQMatcher.from_json()
    if args.question:
        query = " ".join(args.question)
        print(format_matches(query, matcher.search(query, top_k=args.top), matcher.threshold))
        return

    print("University FAQ Matcher — type a question, or 'quit' to exit.")
    while True:
        try:
            query = input("\nYour question: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if query.lower() in {"quit", "exit"}:
            break
        try:
            print(format_matches(query, matcher.search(query, top_k=args.top), matcher.threshold))
        except ValueError as error:
            print(error)


if __name__ == "__main__":
    main()
