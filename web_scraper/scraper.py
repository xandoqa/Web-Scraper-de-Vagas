"""
Web Scraper de Vagas Remotas
Stack: httpx + csv/json (stdlib)
"""
import httpx, csv, json
from dataclasses import dataclass, asdict, field
from typing import List
from datetime import datetime

@dataclass
class Job:
    title: str
    company: str
    location: str
    url: str
    scraped_at: str = field(default_factory=lambda: datetime.now().isoformat())

def scrape_jobs(query: str) -> List[Job]:
    headers = {"Accept": "application/json", "User-Agent": "JobScraper/1.0"}
    try:
        r = httpx.get("https://remoteok.com/api", headers=headers, timeout=10)
        jobs = r.json()[1:]
        results = []
        for j in jobs:
            if query.lower() in j.get("position", "").lower():
                results.append(Job(
                    title=j.get("position", ""),
                    company=j.get("company", ""),
                    location=j.get("location", "Remote"),
                    url=j.get("url", "")
                ))
        return results[:20]
    except Exception as e:
        print(f"Erro: {e}")
        return []

def save_csv(jobs: List[Job], filename="jobs.csv"):
    if not jobs: return
    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=asdict(jobs[0]).keys())
        writer.writeheader()
        writer.writerows([asdict(j) for j in jobs])
    print(f"✓ {len(jobs)} vagas em {filename}")

def save_json(jobs: List[Job], filename="jobs.json"):
    with open(filename, "w", encoding="utf-8") as f:
        json.dump([asdict(j) for j in jobs], f, ensure_ascii=False, indent=2)
    print(f"✓ JSON salvo em {filename}")

if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("query", help="Ex: python, data, devops")
    p.add_argument("--format", choices=["csv", "json", "both"], default="csv")
    args = p.parse_args()
    jobs = scrape_jobs(args.query)
    if args.format in ("csv","both"): save_csv(jobs)
    if args.format in ("json","both"): save_json(jobs)
