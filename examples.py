"""Original fictional support-policy examples."""

EXAMPLES = [
    {
        "name": "supported",
        "reference": "Customers can return unopened lamps within 30 days.",
        "answer": "Customers can return unopened lamps within 30 days.",
        "verdict": "supported",
        "relation": "supports",
    },
    {
        "name": "unsupported",
        "reference": "Customers cannot return custom lamps.",
        "answer": "Customers can return custom lamps.",
        "verdict": "unsupported",
        "relation": "contradicts",
    },
    {
        "name": "partial",
        "reference": "Customers can return unopened lamps.",
        "answer": "Customers can return unopened lamps within 30 days.",
        "verdict": "partial",
        "relation": "no_evidence",
    },
]
