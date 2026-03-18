"""NLP + regex pipeline to extract structured deal data from press releases."""

import logging
import re

from sqlalchemy.orm import Session

from app.config import (
    MIN_ENTERPRISE_VALUE, MAX_ENTERPRISE_VALUE,
    US_STATES, MAJOR_CITIES,
)
from app.models import RawPressRelease, Deal
from app.utils.money_parser import extract_deal_value, extract_multiples
from app.utils.text_cleaning import strip_html
from app.services.sector_classifier import classify_sector

logger = logging.getLogger(__name__)

# Lazy-load spaCy to avoid import cost at module level
_nlp = None


def _get_nlp():
    global _nlp
    if _nlp is None:
        try:
            import spacy
            _nlp = spacy.load("en_core_web_sm")
        except OSError:
            logger.warning("spaCy model not found. Running without NER.")
            _nlp = False
    return _nlp if _nlp else None


# Patterns for buyer/target role assignment
ACQUISITION_PATTERNS = [
    re.compile(r'(.+?)\s+(?:has acquired|acquires|completed (?:the |its )?acquisition of|announces? (?:the )?acquisition of)\s+(.+?)(?:\s*[,.]|\s+from)', re.IGNORECASE),
    re.compile(r'(.+?)\s+(?:to acquire|to purchase|enters? (?:into )?(?:a )?definitive agreement to acquire)\s+(.+?)(?:\s*[,.])', re.IGNORECASE),
    re.compile(r'(.+?)\s+(?:completes? (?:the )?(?:purchase|buyout|buy-out) of)\s+(.+?)(?:\s*[,.])', re.IGNORECASE),
]

SELLER_PATTERN = re.compile(
    r'from\s+(.+?)(?:\s*[,.]|\s+for\s)',
    re.IGNORECASE,
)

PE_BACKER_PATTERN = re.compile(
    r'(.+?),?\s+(?:a portfolio company of|backed by|an? .+? company of)\s+(.+?)(?:\s*[,.])',
    re.IGNORECASE,
)


def _extract_entities_spacy(text: str) -> dict:
    """Use spaCy NER to extract organizations, monetary values, and locations."""
    nlp = _get_nlp()
    if not nlp:
        return {"orgs": [], "money": [], "gpes": []}

    doc = nlp(text[:2000])  # Limit text length for performance
    return {
        "orgs": [ent.text for ent in doc.ents if ent.label_ == "ORG"],
        "money": [ent.text for ent in doc.ents if ent.label_ == "MONEY"],
        "gpes": [ent.text for ent in doc.ents if ent.label_ == "GPE"],
    }


def _assign_roles(title: str, summary: str) -> dict:
    """Determine buyer, seller, target from text patterns."""
    text = f"{title}. {summary}"
    result = {"buyer": None, "seller": None, "target": None}

    for pattern in ACQUISITION_PATTERNS:
        match = pattern.search(text)
        if match:
            result["buyer"] = match.group(1).strip()
            result["target"] = match.group(2).strip()
            break

    # Check for seller
    seller_match = SELLER_PATTERN.search(text)
    if seller_match:
        result["seller"] = seller_match.group(1).strip()

    # Check for PE backer pattern
    if not result["buyer"]:
        backer_match = PE_BACKER_PATTERN.search(text)
        if backer_match:
            result["target"] = backer_match.group(1).strip()
            result["buyer"] = backer_match.group(2).strip()

    # Clean up extracted names (remove trailing punctuation, quotes)
    for key in ("buyer", "seller", "target"):
        if result[key]:
            result[key] = result[key].strip(' "\'.,;:')
            if len(result[key]) > 100:
                result[key] = result[key][:100]

    return result


def _extract_geography(text: str, gpe_entities: list[str]) -> str:
    """Determine geography from text and NER entities."""
    # Check GPE entities against known states and cities
    for gpe in gpe_entities:
        gpe_clean = gpe.strip()
        if gpe_clean in US_STATES:
            return gpe_clean
        if gpe_clean in MAJOR_CITIES:
            return MAJOR_CITIES[gpe_clean]

    # Fallback: search text for state names
    text_lower = text.lower()
    for state_name in US_STATES:
        if state_name.lower() in text_lower:
            return state_name

    # Check for major cities
    for city, state in MAJOR_CITIES.items():
        if city.lower() in text_lower:
            return state

    return "Not Specified"


def _compute_confidence(roles: dict, deal_value: float | None, sector: str, title: str) -> float:
    """Heuristic confidence score 0.0-1.0."""
    score = 0.0
    if roles.get("buyer"):
        score += 0.2
    if roles.get("target"):
        score += 0.2
    if deal_value is not None:
        score += 0.3
    if sector != "Other":
        score += 0.1
    # Check for strong deal keywords in title
    title_lower = title.lower()
    strong_keywords = ["acquires", "acquisition", "acquired", "buyout", "merger"]
    if any(kw in title_lower for kw in strong_keywords):
        score += 0.2
    return min(score, 1.0)


def process_press_releases(db: Session) -> int:
    """Process unprocessed press releases that are potential deals.

    Returns the number of deals extracted.
    """
    unprocessed = (
        db.query(RawPressRelease)
        .filter_by(is_deal=True, is_processed=False)
        .all()
    )

    deals_created = 0

    for pr in unprocessed:
        try:
            text = f"{pr.title}. {pr.summary or ''}"

            # Extract entities
            entities = _extract_entities_spacy(text)

            # Assign roles
            roles = _assign_roles(pr.title, pr.summary or "")

            # If no buyer from patterns, try first ORG entity
            if not roles["buyer"] and entities["orgs"]:
                roles["buyer"] = entities["orgs"][0]
            if not roles["target"] and len(entities["orgs"]) > 1:
                roles["target"] = entities["orgs"][1]

            # Extract deal value
            deal_value = extract_deal_value(text, MIN_ENTERPRISE_VALUE, MAX_ENTERPRISE_VALUE)

            # Extract multiples
            multiples = extract_multiples(text)

            # Classify sector
            sector = classify_sector(text)

            # Extract geography
            geography = _extract_geography(text, entities["gpes"])

            # Compute confidence
            confidence = _compute_confidence(roles, deal_value, sector, pr.title)

            # Create deal record
            deal = Deal(
                press_release_id=pr.id,
                buyer=roles["buyer"],
                seller=roles["seller"],
                target=roles["target"],
                deal_value=deal_value,
                ev_ebitda=multiples["ev_ebitda"],
                ev_revenue=multiples["ev_revenue"],
                sector=sector,
                geography=geography,
                deal_date=pr.published_at.date() if pr.published_at else None,
                headline=pr.title,
                source_url=pr.link,
                confidence_score=confidence,
            )
            db.add(deal)
            deals_created += 1

            pr.is_processed = True

        except Exception as e:
            logger.error("Error processing press release %s: %s", pr.id, e)
            pr.is_processed = True  # Mark as processed to avoid infinite retries

    db.commit()
    logger.info("Extracted %d deals from %d press releases", deals_created, len(unprocessed))
    return deals_created
