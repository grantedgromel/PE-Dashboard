"""Parse monetary values from text into USD millions."""

import re


MONEY_PATTERNS = [
    # "$150 million" / "$150M" / "~$200 million" / "approximately $300 million"
    re.compile(
        r'(?:approximately|approx\.?|~|about|nearly|over|more than|up to|roughly)?\s*'
        r'\$\s*([\d,]+(?:\.\d+)?)\s*(billion|million|mil|mm|m|b)\b',
        re.IGNORECASE,
    ),
    # "$1.2B" / "$150M" (no space)
    re.compile(
        r'\$\s*([\d,]+(?:\.\d+)?)\s*(B|M)\b',
    ),
]

MULTIPLIER_MAP = {
    "billion": 1000.0,
    "b": 1000.0,
    "million": 1.0,
    "mil": 1.0,
    "mm": 1.0,
    "m": 1.0,
}


def parse_money_values(text: str) -> list[float]:
    """Extract all monetary values from text, returned in USD millions."""
    values = []
    for pattern in MONEY_PATTERNS:
        for match in pattern.finditer(text):
            num_str = match.group(1).replace(",", "")
            unit = match.group(2).lower()
            try:
                amount = float(num_str)
                multiplier = MULTIPLIER_MAP.get(unit, 1.0)
                values.append(amount * multiplier)
            except ValueError:
                continue
    return values


def extract_deal_value(text: str, min_val: float = 10.0, max_val: float = 500.0) -> float | None:
    """Extract the most likely deal value in $M from text, filtering to LMM range."""
    values = parse_money_values(text)
    # Filter to the LMM range
    lmm_values = [v for v in values if min_val <= v <= max_val]
    if lmm_values:
        return max(lmm_values)  # Largest value in range is most likely the EV
    return None


MULTIPLE_PATTERN = re.compile(
    r'(\d+\.?\d*)\s*[xX]\s*(EBITDA|Revenue|Sales|Earnings)',
    re.IGNORECASE,
)


def extract_multiples(text: str) -> dict[str, float | None]:
    """Extract EV/EBITDA and EV/Revenue multiples from text."""
    result = {"ev_ebitda": None, "ev_revenue": None}
    for match in MULTIPLE_PATTERN.finditer(text):
        value = float(match.group(1))
        metric = match.group(2).lower()
        if metric in ("ebitda", "earnings"):
            result["ev_ebitda"] = value
        elif metric in ("revenue", "sales"):
            result["ev_revenue"] = value
    return result
