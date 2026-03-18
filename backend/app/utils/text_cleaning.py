"""Utilities for cleaning press release text."""

import re
from html import unescape

from bs4 import BeautifulSoup


def strip_html(html_text: str) -> str:
    """Remove HTML tags and decode entities."""
    if not html_text:
        return ""
    soup = BeautifulSoup(html_text, "html.parser")
    text = soup.get_text(separator=" ")
    text = unescape(text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text


def normalize_whitespace(text: str) -> str:
    """Collapse multiple whitespace characters into single spaces."""
    return re.sub(r'\s+', ' ', text).strip()
