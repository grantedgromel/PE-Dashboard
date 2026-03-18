import logging
import re

from config import MIN_ENTERPRISE_VALUE, MAX_ENTERPRISE_VALUE, US_STATES, MAJOR_CITIES
from database import RawPressRelease, Deal
from utils.money_parser import extract_deal_value, extract_multiples
from services.sector_classifier import classify_sector

logger = logging.getLogger(__name__)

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


ACQUISITION_PATTERNS = [
    re.compile(r'(.+?)\s+(?:has acquired|acquires|completed (?:the |its )?acquisition of|announces? (?:the )?acquisition of)\s+(.+?)(?:\s*[,.]|\s+from)', re.IGNORECASE),
    re.compile(r'(.+?)\s+(?:to acquire|to purchase|enters? (?:into )?(?:a )?definitive agreement to acquire)\s+(.+?)(?:\s*[,.])', re.IGNORECASE),
    re.compile(r'(.+?)\s+(?:completes? (?:the )?(?:purchase|buyout|buy-out) of)\s+(.+?)(?:\s*[,.])', re.IGNORECASE),
]

SELLER_PATTERN = re.compile(r'from\s+(.+?)(?:\s*[,.]|\s+for\s)', re.IGNORECASE)
PE_BACKER_PATTERN = re.compile(r'(.+?),?\s+(?:a portfolio company of|backed by|an? .+? company of)\s+(.+?)(?:\s*[,.])', re.IGNORECASE)


def _extract_entities_spacy(text: str) -> dict:
    nlp = _get_nlp()
    if not nlp:
        return {"orgs": [], "money": [], "gpes": []}
    doc = nlp(text[:2000])
    return {
        "orgs": [ent.text for ent in doc.ents if ent.label_ == "ORG"],
        "money": [ent.text for ent in doc.ents if ent.label_ == "MONEY"],
        "gpes": [ent.text for ent in doc.ents if ent.label_ == "GPE"],
    }


def _assign_roles(title: str, summary: str) -> dict:
    text = f"{title}. {summary}"
    result = {"buyer": None, "seller": None, "target": None}
    for pattern in ACQUISITION_PATTERNS:
        match = pattern.search(text)
        if match:
            result["buyer"] = match.group(1).strip()
            result["target"] = match.group(2).strip()
            break
    seller_match = SELLER_PATTERN.search(text)
    if seller_match:
        result["seller"] = seller_match.group(1).strip()
    if not result["buyer"]:
        backer_match = PE_BACKER_PATTERN.search(text)
        if backer_match:
            result["target"] = backer_match.group(1).strip()
            result["buyer"] = backer_match.group(2).strip()
    for key in ("buyer", "seller", "target"):
        if result[key]:
            result[key] = result[key].strip(' "\'.,;:')[:100]
    return result


def _extract_geography(text: str, gpe_entities: list[str]) -> str:
    for gpe in gpe_entities:
        gpe_clean = gpe.strip()
        if gpe_clean in US_STATES:
            return gpe_clean
        if gpe_clean in MAJOR_CITIES:
            return MAJOR_CITIES[gpe_clean]
    text_lower = text.lower()
    for state_name in US_STATES:
        if state_name.lower() in text_lower:
            return state_name
    for city, state in MAJOR_CITIES.items():
        if city.lower() in text_lower:
            return state
    return "Not Specified"


def _compute_confidence(roles, deal_value, sector, title):
    score = 0.0
    if roles.get("buyer"):
        score += 0.2
    if roles.get("target"):
        score += 0.2
    if deal_value is not None:
        score += 0.3
    if sector != "Other":
        score += 0.1
    title_lower = title.lower()
    if any(kw in title_lower for kw in ["acquires", "acquisition", "acquired", "buyout", "merger"]):
        score += 0.2
    return min(score, 1.0)


def process_press_releases(db) -> int:
    unprocessed = db.query(RawPressRelease).filter_by(is_deal=True, is_processed=False).all()
    deals_created = 0
    for pr in unprocessed:
        try:
            text = f"{pr.title}. {pr.summary or ''}"
            entities = _extract_entities_spacy(text)
            roles = _assign_roles(pr.title, pr.summary or "")
            if not roles["buyer"] and entities["orgs"]:
                roles["buyer"] = entities["orgs"][0]
            if not roles["target"] and len(entities["orgs"]) > 1:
                roles["target"] = entities["orgs"][1]
            deal_value = extract_deal_value(text, MIN_ENTERPRISE_VALUE, MAX_ENTERPRISE_VALUE)
            multiples = extract_multiples(text)
            sector = classify_sector(text)
            geography = _extract_geography(text, entities["gpes"])
            confidence = _compute_confidence(roles, deal_value, sector, pr.title)
            deal = Deal(
                press_release_id=pr.id, buyer=roles["buyer"], seller=roles["seller"],
                target=roles["target"], deal_value=deal_value,
                ev_ebitda=multiples["ev_ebitda"], ev_revenue=multiples["ev_revenue"],
                sector=sector, geography=geography,
                deal_date=pr.published_at.date() if pr.published_at else None,
                headline=pr.title, source_url=pr.link, confidence_score=confidence,
            )
            db.add(deal)
            deals_created += 1
            pr.is_processed = True
        except Exception as e:
            logger.error("Error processing press release %s: %s", pr.id, e)
            pr.is_processed = True
    db.commit()
    return deals_created
