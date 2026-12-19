# Grounded claim checker

Checks an answer against a reference policy with deterministic, standard-library Python rules. No API keys, external services, or dependencies are required. The examples use fictional policies.

Run all tests from this directory with `python -m unittest -v`.

## Usage

```sh
python grounded_checker.py --reference "Lamps are blue." --answer "Lamps are blue."
python grounded_checker.py --reference-file policy.txt --answer-file answer.txt
```

Each input may independently use its text or UTF-8 file flag. The CLI prints JSON. Python callers can use `check_claims(reference_text, answer)` from `grounded_checker`.

Each result includes `claim`, `verdict` (`supported`, `partial`, or `unsupported`), `relation` (`supports`, `contradicts`, or `no_evidence`), and `evidence` (the matched reference clause, or null). Partial matches use `no_evidence` because the full claim is not established.

## Limitations

The checker splits sentences and a few explicit clause boundaries, then compares words, order, negation, and numbers. It recognizes a narrow set of contradictions. Similar wording can still mislead it, especially with scope, conditions, exceptions, paraphrases, and multiple facts in one clause. Unsupported can mean missing evidence, and a partial match does not establish the whole claim. Review important decisions manually.
