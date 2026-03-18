"""Keyword-based sector classification for deals."""

from app.config import SECTORS


def classify_sector(text: str) -> str:
    """Classify a press release into a sector based on keyword matching.

    Returns the sector with the most keyword hits, or "Other" if none match.
    """
    if not text:
        return "Other"

    text_lower = text.lower()
    scores: dict[str, int] = {}

    for sector, keywords in SECTORS.items():
        count = sum(1 for kw in keywords if kw in text_lower)
        if count > 0:
            scores[sector] = count

    if not scores:
        return "Other"

    return max(scores, key=scores.get)
