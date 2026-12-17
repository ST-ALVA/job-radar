TOO_SENIOR = [
    "director", "head of", "vp", "vice president", "chief", "staff ", "principal", "senior", "supervisor", "manager",
]

REMOTE_REGIONS = [
    # LATAM
    "latam", "latin america", "latinoamerica", "latinoamérica",
    "america latina", "américa latina", "south america",
    # Mexico
    "mexico", "méxico", "cdmx", "baja",
    # broad
    "americas", "worldwide", "anywhere", "global", "international", "australia"
]


ANALYTICS_WORDS = ["analy", "insight", "data", "intelligence", "revenue", "pricing"]
MARKETING_WORDS = ["marketing", "growth", "lifecycle", "crm", "brand", "creative",
                   "martech", "campaign", "ads", "customer"]

def level_ok(title):
    title = title.lower()
    return not any(word in title for word in TOO_SENIOR)

def remote_ok(location, is_remote=False):
    location = location.lower().strip()
    if "remot" not in location and not is_remote:
        return False
    if location in ("remote", ""):
        return True
    return any(region in location for region in REMOTE_REGIONS)

def mix_ok(title):
    title = title.lower()
    has_analytics = any(word in title for word in ANALYTICS_WORDS)
    has_marketing = any(word in title for word in MARKETING_WORDS)
    return has_analytics and has_marketing

def fit_score(job):
    return (
        level_ok(job["title"])
        + remote_ok(job["location"], job["is_remote"])
        + mix_ok(job["title"])
    )