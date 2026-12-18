import csv 

import logging 
from src.extract import greenhouse, lever, ashby

from src.filter import matches_title
from src.score import fit_score, remote_ok, level_ok

from datetime import date, timedelta

from collections import Counter
from src.skills import SKILLS


ADAPTERS = {
    "greenhouse": greenhouse,
    "lever": lever,
    "ashby": ashby, 
}

def load_companies(path="companies.csv"):
    with open(path, newline="")as f:
        return list(csv.DictReader(f))

logger = logging.getLogger(__name__)

def run():
    results = []
    for company in load_companies():
        adapter = ADAPTERS.get(company["ats"])
        if adapter is None:
            continue
        try:
            raw_jobs = adapter.fetch_jobs(company["slug"])
        except Exception as error:
            logger.error("Skipping %s: %s", company["company"], error)
            continue
        for raw in raw_jobs:
            job = adapter.parse_job(raw)
            job["company"] = company["company"]
            results.append(job)
    return results

def dedupe(jobs):
    merged = {}
    for job in jobs:
        key = (job["company"], job['title'])
        if key in merged:
            merged[key]["location"] += "; " + job["location"]
            merged[key]["is_remote"] = merged[key]["is_remote"] or job["is_remote"]
        else:
            merged[key] = dict(job)
    return list(merged.values())

if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO, 
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    jobs = dedupe(run())
    print(f"{len(jobs)} jobs collected")
    remote_jobs = [job for job in jobs if remote_ok(job["location"], job["is_remote"])]
    print(f"{len(remote_jobs)} of {len(jobs)} are remote from Mexico")
    matches = [job for job in jobs if matches_title(job["title"])]
    print(f"{len(matches)} match your titles...")

    for job in matches:
        job["score"] = fit_score(job)
    matches.sort(key=lambda job: (job["score"], job["published_at"]), reverse = True)

    cutoff = (date.today() - timedelta(days=90)).isoformat()
    
    shortlist = [job for job in matches if remote_ok(job["location"], job["is_remote"])
                 and level_ok(job["title"])
                 and job["published_at"] >= cutoff]
    print(f"\n{len(shortlist)} on your shortlist:")
    for job in shortlist:
        print(f'{job["score"]}/3  {job["company"]:<20}  {job["title"]}  -- {job["published_at"]}')
        print(f'     {job["url"]}')

    strong = [job for job in matches if job["score"] >= 2]

    counts = Counter()
    for job in strong:
        text = job["description"].lower()
        for skill in SKILLS:
            if skill in text and skill not in job["company"].lower():
                counts[skill] += 1
    print(f"\nSkills across {len(strong)} strong matches:")
    for skill, n in counts.most_common():
        print(f"{n:>4}  {skill}")

    missed = [job for job in jobs if remote_ok(job["location"], job["is_remote"]) and not matches_title(job["title"])]
    for job in missed:
        print(f'{job["company"]:<20}  {job["title"]}')

    # for job in matches:
    #     print(f'{job["score"]}/3  {job["company"]:<20}  {job["title"]}    [{job["location"]}] -- {job["published_at"]}')

    manual = [
        c["company"] for c in load_companies()
        if c["tier"] == "1" and c["ats"] not in ADAPTERS
    ]
    print(f"\nCheck by hand:", ", ".join(manual))