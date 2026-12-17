import logging
import time
import requests
import html
from datetime import datetime, timezone

from src.utils import strip_html

logger = logging.getLogger(__name__)

MAX_RETRIES = 3

def fetch_jobs(slug):
    url = f"https://api.lever.co/v0/postings/{slug}?mode=json"
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            logger.info("Fetching jobs for %s (attempt %d)", slug, attempt)
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            jobs = response.json()
            logger.info("Got %d jobs for %s", len(jobs), slug)
            return jobs
        except requests.exceptions.RequestException as error:
            status = error.response.status_code if error.response is not None else None
            if status is not None and 400 <= status < 500 and status != 429:
                logger.error("Permanent error %d for %s, not retrying", status, slug)
                raise
            logger.warning("Attempt %d failed for %s: %s", attempt, slug, error)
            if attempt == MAX_RETRIES:
                raise
            time.sleep(2 ** attempt)

def parse_job(raw):
    sections = " ".join(
        item["text"] + " " + strip_html(item["content"])
        for item in raw.get("lists", [])
    )
    description = raw.get("descriptionPlain", "") + " " + sections + " " + raw.get("additionalPlain", "")

    return{
        "job_id": raw["id"], 
        "title": html.unescape(html.unescape(raw["text"])), 
        "location": raw["categories"].get("location", ""), 
        "url": raw["hostedUrl"], 
        "published_at": datetime.fromtimestamp(raw["createdAt"] / 1000, tz=timezone.utc).date().isoformat(), 
        "is_remote": raw.get("workplaceType") == "remote", 
        "description": description, 
    }

if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO, 
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    jobs = fetch_jobs("despegar")
    job = parse_job(jobs[0])
    print([item["text"] for item in jobs[0].get("lists", [])])
    print(job["description"][-600:])