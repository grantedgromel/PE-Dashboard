import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{BASE_DIR / 'pe_deals.db'}")

RSS_FEED_URLS = [
    "https://feed.businesswire.com/rss/home/?rss=G1QFDERJXkJeEF9eWA==",
]

POLL_INTERVAL_MINUTES = int(os.getenv("POLL_INTERVAL_MINUTES", "15"))

MIN_ENTERPRISE_VALUE = 10    # $10M
MAX_ENTERPRISE_VALUE = 500   # $500M

MIN_CONFIDENCE_SCORE = 0.4

DEAL_KEYWORDS = [
    "acquires", "acquisition", "acquired by", "merger", "private equity",
    "portfolio company", "management buyout", "leveraged buyout",
    "recapitalization", "has been acquired", "completed the sale",
    "definitive agreement", "completed its acquisition", "announces acquisition",
    "strategic acquisition", "completes acquisition", "buyout",
    "acquired the assets", "purchase agreement", "equity investment",
    "growth investment", "platform acquisition", "add-on acquisition",
    "bolt-on acquisition", "capital partners", "equity partners",
]

SECTORS = {
    "Healthcare": [
        "healthcare", "health care", "medical", "pharma", "pharmaceutical",
        "biotech", "hospital", "clinical", "life sciences", "medtech",
        "medical device", "diagnostics", "therapeutics", "patient care",
    ],
    "Technology": [
        "software", "saas", "cloud", "cybersecurity", "fintech", "ai ",
        "artificial intelligence", "machine learning", "data analytics",
        "it services", "information technology", "tech", "digital",
        "platform", "automation",
    ],
    "Industrials": [
        "manufacturing", "industrial", "aerospace", "defense", "engineering",
        "construction", "building products", "machinery", "chemicals",
        "metals", "mining",
    ],
    "Business Services": [
        "consulting", "staffing", "outsourcing", "professional services",
        "facilities", "janitorial", "waste management", "environmental services",
        "marketing services", "insurance services",
    ],
    "Consumer": [
        "consumer", "retail", "e-commerce", "ecommerce", "apparel",
        "restaurant", "hospitality", "leisure", "entertainment", "media",
        "brand",
    ],
    "Financial Services": [
        "financial services", "insurance", "banking", "wealth management",
        "asset management", "fintech", "payments", "lending", "credit",
    ],
    "Energy": [
        "energy", "oil", "gas", "renewable", "solar", "wind", "utilities",
        "power", "pipeline",
    ],
    "Food & Beverage": [
        "food", "beverage", "nutrition", "snack", "dairy", "bakery",
        "restaurant chain", "food service", "agriculture",
    ],
    "Transportation & Logistics": [
        "transportation", "logistics", "trucking", "freight", "shipping",
        "supply chain", "warehousing", "distribution",
    ],
    "Education": [
        "education", "edtech", "training", "learning", "school",
        "university", "academic",
    ],
}

CORS_ORIGINS = [
    "http://localhost:5173",
    "http://localhost:3000",
    "http://127.0.0.1:5173",
]

ENABLE_FULL_PAGE_FETCH = True

US_STATES = {
    "Alabama": "AL", "Alaska": "AK", "Arizona": "AZ", "Arkansas": "AR",
    "California": "CA", "Colorado": "CO", "Connecticut": "CT", "Delaware": "DE",
    "Florida": "FL", "Georgia": "GA", "Hawaii": "HI", "Idaho": "ID",
    "Illinois": "IL", "Indiana": "IN", "Iowa": "IA", "Kansas": "KS",
    "Kentucky": "KY", "Louisiana": "LA", "Maine": "ME", "Maryland": "MD",
    "Massachusetts": "MA", "Michigan": "MI", "Minnesota": "MN",
    "Mississippi": "MS", "Missouri": "MO", "Montana": "MT", "Nebraska": "NE",
    "Nevada": "NV", "New Hampshire": "NH", "New Jersey": "NJ",
    "New Mexico": "NM", "New York": "NY", "North Carolina": "NC",
    "North Dakota": "ND", "Ohio": "OH", "Oklahoma": "OK", "Oregon": "OR",
    "Pennsylvania": "PA", "Rhode Island": "RI", "South Carolina": "SC",
    "South Dakota": "SD", "Tennessee": "TN", "Texas": "TX", "Utah": "UT",
    "Vermont": "VT", "Virginia": "VA", "Washington": "WA",
    "West Virginia": "WV", "Wisconsin": "WI", "Wyoming": "WY",
    "District of Columbia": "DC",
}

MAJOR_CITIES = {
    "New York": "New York", "Los Angeles": "California", "Chicago": "Illinois",
    "Houston": "Texas", "Phoenix": "Arizona", "Philadelphia": "Pennsylvania",
    "San Antonio": "Texas", "San Diego": "California", "Dallas": "Texas",
    "San Jose": "California", "Austin": "Texas", "Jacksonville": "Florida",
    "Fort Worth": "Texas", "Columbus": "Ohio", "Charlotte": "North Carolina",
    "Indianapolis": "Indiana", "San Francisco": "California",
    "Seattle": "Washington", "Denver": "Colorado", "Nashville": "Tennessee",
    "Oklahoma City": "Oklahoma", "Portland": "Oregon", "Las Vegas": "Nevada",
    "Memphis": "Tennessee", "Louisville": "Kentucky", "Baltimore": "Maryland",
    "Milwaukee": "Wisconsin", "Albuquerque": "New Mexico", "Tucson": "Arizona",
    "Fresno": "California", "Sacramento": "California", "Mesa": "Arizona",
    "Kansas City": "Missouri", "Atlanta": "Georgia", "Omaha": "Nebraska",
    "Colorado Springs": "Colorado", "Raleigh": "North Carolina",
    "Miami": "Florida", "Minneapolis": "Minnesota", "Cleveland": "Ohio",
    "Tampa": "Florida", "St. Louis": "Missouri", "Pittsburgh": "Pennsylvania",
    "Cincinnati": "Ohio", "Boston": "Massachusetts", "Detroit": "Michigan",
}
