"""Deterministic, conservative lexical checks for policy-grounded claims."""

import argparse
import json
import re
from pathlib import Path


def split_claims(text):
    """Split sentences and a few explicit clause boundaries."""
    parts = re.split(
        r"(?<=[.!?])\s+|[;\n]+|\s+(?:and|but)\s+(?=(?:you|we|it|they|the|your|our)\b)",
        text.strip(), flags=re.IGNORECASE,
    )
    return [part.strip() for part in parts if part.strip()]


_STOP = set("a an the is are was were be been being do does did".split())
_NEG = {"not", "never", "no", "cannot", "without"}


def _words(text):
    text = text.lower().replace("’", "'")
    text = re.sub(r"\bcannot\b|\bcan't\b", "can not", text)
    text = re.sub(r"\bwon't\b", "will not", text)
    text = re.sub(r"n't\b", " not", text)
    return re.findall(r"\d+(?:\.\d+)?|[a-z]+", text)


def _features(text):
    words = _words(text)
    negative = bool(set(words) & _NEG)
    # Keep qualifiers and numbers so changes cannot silently count as support.
    content = set(words) - _STOP - _NEG
    return content, negative


def _compare(claim, evidence):
    c, cn = _features(claim)
    e, en = _features(evidence)
    shared = c & e
    if not c or not shared:
        return 0, "unsupported", "no_evidence"
    # Require substantial alignment before interpreting polarity or numbers.
    cnumbers = {w for w in c if w[0].isdigit()}
    enumbers = {w for w in e if w[0].isdigit()}
    core_c, core_e = c - cnumbers, e - enumbers
    ordered_c = [w for w in _words(claim) if w not in _STOP and w not in _NEG]
    ordered_e = [w for w in _words(evidence) if w not in _STOP and w not in _NEG]
    aligned = bool(core_c) and [w for w in ordered_c if not w[0].isdigit()] == [w for w in ordered_e if not w[0].isdigit()]
    if aligned and cnumbers == enumbers and cn != en:
        return len(shared), "unsupported", "contradicts"
    if aligned and cnumbers and enumbers and cnumbers != enumbers and cn == en:
        return len(shared), "unsupported", "contradicts"
    # Word order matters for support (e.g. who pays whom).
    if ordered_c == ordered_e and cn == en:
        return len(shared) + 1000, "supported", "supports"
    # A close match with missing details or changed qualifiers needs review.
    if len(shared) >= 2 and len(shared) / max(len(c), len(e)) >= 0.5:
        return len(shared), "partial", "no_evidence"
    return 0, "unsupported", "no_evidence"


def check_claims(reference_text, answer):
    """Return claim, verdict, relation and matched reference text for each claim.

    Relation describes the evidence relationship. Partial matches use no_evidence
    because they do not establish the complete claim.
    """
    references = split_claims(reference_text)
    results = []
    for claim in split_claims(answer):
        best = (0, "unsupported", "no_evidence")
        matched = None
        for reference in references:
            candidate = _compare(claim, reference)
            if candidate[0] > best[0]:
                best, matched = candidate, reference
        results.append({"claim": claim, "verdict": best[1], "relation": best[2],
                        "evidence": matched})
    return results


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    reference = parser.add_mutually_exclusive_group(required=True)
    reference.add_argument("--reference")
    reference.add_argument("--reference-file", type=Path)
    answer = parser.add_mutually_exclusive_group(required=True)
    answer.add_argument("--answer")
    answer.add_argument("--answer-file", type=Path)
    args = parser.parse_args(argv)
    try:
        reference_text = args.reference_file.read_text(encoding="utf-8") if args.reference_file else args.reference
        answer_text = args.answer_file.read_text(encoding="utf-8") if args.answer_file else args.answer
    except (OSError, UnicodeError) as exc:
        parser.error(str(exc))
    print(json.dumps(check_claims(reference_text, answer_text), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
