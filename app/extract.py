"""Deterministic rule based extraction of brand deal terms from pasted text.

No network calls, no external APIs. Every rule here is a plain regex over
the text the user pasted.
"""

import re

FORMAT_WORDS = {
    "reel": "reel",
    "reels": "reel",
    "story": "story",
    "stories": "story",
    "post": "post",
    "posts": "post",
    "video": "video",
    "videos": "video",
    "tiktok": "video",
    "tiktoks": "video",
    "short": "video",
    "shorts": "video",
}

MONEY_RE = re.compile(r"\$\s?([\d,]+(?:\.\d{2})?)")


def _money_value(match):
    return float(match.group(1).replace(",", ""))


def extract_brand(text):
    patterns = [
        r"Brand:\s*([A-Za-z0-9][A-Za-z0-9 &.'-]+)",
        r"from\s+([A-Z][A-Za-z0-9&]+(?:\s+[A-Z][A-Za-z0-9&]+){0,2})\s+(?:team|here|brand|partnerships)",
        r"(?:I am|I'm|this is)\s+\w+\s+from\s+([A-Z][A-Za-z0-9&]+(?:\s+[A-Z][A-Za-z0-9&]+){0,2})",
        r"([A-Z][A-Za-z0-9]+(?:\s+[A-Z][A-Za-z0-9]+){0,1})\s+(?:is|would like|wants) to (?:partner|collaborate|work with you)",
    ]
    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            brand = match.group(1).strip().rstrip(".,")
            brand = re.sub(r"\s+(team|here|brand)$", "", brand, flags=re.I).strip()
            if brand:
                return brand
    return None


def extract_rate(text):
    matches = list(MONEY_RE.finditer(text))
    if not matches:
        return None
    keywords = ["rate", "budget", "offer", "compensation",
                "flat", "total", "price"]
    best = None
    best_score = -1
    for match in matches:
        start = max(0, match.start() - 60)
        end = min(len(text), match.end() + 60)
        window = text[start:end].lower()
        score = sum(1 for word in keywords if word in window)
        if score > best_score:
            best_score = score
            best = match
    if best_score > 0:
        return _money_value(best)
    return max(_money_value(m) for m in matches)


def extract_deliverables(text):
    found = {}
    counted = re.finditer(
        r"(\d+)\s*(reels?|stories|story|posts?|videos?|tiktoks?|shorts?)",
        text, re.I)
    for match in counted:
        fmt = FORMAT_WORDS[match.group(2).lower()]
        # First mention wins: deal emails often restate the same
        # deliverables later in the text.
        if fmt not in found:
            found[fmt] = int(match.group(1))
    worded = re.finditer(
        r"\b(?:a|an|one)\s+(reel|story|post|video|tiktok|short)\b",
        text, re.I)
    for match in worded:
        fmt = FORMAT_WORDS[match.group(1).lower()]
        if fmt not in found:
            found[fmt] = 1
    bare = re.finditer(
        r"\b(reels?|stories|posts?|videos?)\b", text, re.I)
    for match in bare:
        fmt = FORMAT_WORDS[match.group(1).lower()]
        if fmt not in found:
            found[fmt] = 1
    return [{"format": fmt, "count": count}
            for fmt, count in sorted(found.items())]


def extract_timeline(text):
    match = re.search(
        r"(?:due in|within|turnaround(?: of)?|deliver in|needed in)\s+(\d+)\s*days?",
        text, re.I)
    if match:
        return {"days": int(match.group(1)), "date": None}
    match = re.search(r"by\s+([A-Z][a-z]+ \d{1,2}(?:, \d{4})?)", text)
    if match:
        return {"days": None, "date": match.group(1)}
    match = re.search(r"deadline[^.]{0,50}?(\d+)\s*days?", text, re.I)
    if match:
        return {"days": int(match.group(1)), "date": None}
    return {"days": None, "date": None}


def extract_exclusivity(text):
    if re.search(r"no exclusivity", text, re.I):
        return {"present": False, "days": 0, "premium": False}
    match = re.search(
        r"(\d+)\s*[-]?\s*(days?|months?)[- ]exclusiv", text, re.I)
    if not match:
        match = re.search(
            r"exclusiv\w*[^.]{0,80}?(\d+)\s*(days?|months?)", text, re.I)
    if match:
        value = int(match.group(1))
        days = value * 30 if match.group(2).lower().startswith("month") else value
        premium = bool(re.search(
            r"exclusivity (fee|premium)|premium for exclusivity|"
            r"extra .*exclusivity|exclusivity uplift", text, re.I))
        return {"present": True, "days": days, "premium": premium}
    if re.search(r"exclusiv", text, re.I):
        return {"present": True, "days": None, "premium": False}
    return {"present": False, "days": 0, "premium": False}


def extract_usage(text):
    lower = text.lower()
    # Strip negated mentions first: "no paid ads" must not read as paid.
    cleaned = re.sub(r"\bno (paid ads|paid media|whitelisting)\b", "", lower)
    cleaned = re.sub(r"\bnot (paid ads|paid media|whitelisting)\b", "", cleaned)
    paid = bool(re.search(
        r"paid ads|paid media|whitelisting|spark ads|boosted|paid usage",
        cleaned))
    organic = bool(re.search(r"organic only|organic use|organic social", lower))
    uplift = bool(re.search(
        r"usage fee|usage uplift|usage rights fee|"
        r"\+\s*\d+%\s*(?:for )?usage|additional .*usage", lower))
    if paid:
        kind = "paid"
    elif organic:
        kind = "organic"
    else:
        kind = "unknown"
    return {"type": kind, "uplift": uplift}


def extract_payment(text):
    match = re.search(r"net\s*(\d+)", text, re.I)
    if match:
        return {"terms": "net " + match.group(1),
                "days": int(match.group(1))}
    if re.search(r"upfront|up front|in advance", text, re.I):
        return {"terms": "upfront", "days": 0}
    if re.search(r"on delivery|on publication|on posting", text, re.I):
        return {"terms": "on delivery", "days": 0}
    match = re.search(r"within\s+(\d+)\s*days? of", text, re.I)
    if match:
        return {"terms": "net " + match.group(1),
                "days": int(match.group(1))}
    return {"terms": None, "days": None}


def extract_terms(text):
    """Extract every deal term the rules can find from pasted text."""
    return {
        "brand": extract_brand(text),
        "rate": extract_rate(text),
        "deliverables": extract_deliverables(text),
        "timeline": extract_timeline(text),
        "exclusivity": extract_exclusivity(text),
        "usage": extract_usage(text),
        "payment": extract_payment(text),
        "rush_fee": bool(re.search(r"rush fee|rush rate|expedited fee",
                                   text, re.I)),
    }
