from config import SECTORS_MAP


def classify_sector(text: str) -> str:
    if not text:
        return "Other"
    text_lower = text.lower()
    scores = {}
    for sector, keywords in SECTORS_MAP.items():
        count = sum(1 for kw in keywords if kw in text_lower)
        if count > 0:
            scores[sector] = count
    if not scores:
        return "Other"
    return max(scores, key=scores.get)
