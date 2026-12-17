TARGET_TITLES = [
    # analytics
    "growth analy", "marketing analy", "data analy", "business analy",
    "product analy", "revenue analy", "pricing analy", "insights",
    "business intelligence",
    # marketing ops / CRM
    "lifecycle", "crm", "marketing technologist", "marketing operations",
    "martech",
    # FDE-adjacent (customer-facing, technical, not pure engineering)
    "solutions analyst", "solutions consultant", "implementation",
    "deployment strategist", "customer success", "ai operations",
    "technical account", "creative strateg",
    "paid advertising",
    "paid media",
    "paid social",
    "performance marketing",
    "growth marketing",
    "optimisation specialist",
    "optimization specialist",
]

EXCLUDE_TITLES = ["engineer", "accounting"]

def matches_title(title):
    title = title.lower()
    if any(word in title for word in EXCLUDE_TITLES):
        return False
    return any(keyword in title for keyword in TARGET_TITLES)