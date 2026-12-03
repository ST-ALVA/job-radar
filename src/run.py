import csv 

import logging 
from src.extract import greenhouse, lever, ashby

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

if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO, 
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    jobs = run()
    print(f"{len(jobs)} jobs collected")