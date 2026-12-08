"""Tiny job feed for freshers. Read, clean, and search job posts."""
import json
import re

CITY_ALIASES = {
    "bangalore": "Bengaluru",
    "gurgaon": "Gurugram",
    "delhi": "New Delhi",
    "navi mumbai": "Mumbai",
}


def load(path="data/jobs.json"):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def normalize_city(city):
    """Normalize city names and aliases without depending on input casing."""
    if not isinstance(city, str):
        return city
    cleaned = " ".join(city.strip().split())
    if not cleaned:
        return cleaned
    return CITY_ALIASES.get(cleaned.casefold(), cleaned.title())


def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    if not isinstance(experience, str):
        return None
    e = experience.casefold()
    if "fresher" in e or "intern" in e:
        return 0
    nums = [float(n) for n in re.findall(r"\d+(?:\.\d+)?", e)]
    if not nums:
        return None
    smallest = min(nums)
    return int(smallest) if smallest.is_integer() else smallest


def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job.get("experience", ""))
    return y is not None and y <= 1


def dedupe(jobs):
    """Remove duplicate posts using case-insensitive company/title/city identity."""
    seen, out = set(), []
    for job in jobs:
        key = (
            str(job.get("company", "")).strip().casefold(),
            str(job.get("title", "")).strip().casefold(),
            str(normalize_city(job.get("city", ""))).casefold(),
        )
        # URL query parameters (including tracking parameters) are deliberately
        # excluded: the feed defines a post by company + title + city.
        if key not in seen:
            seen.add(key)
            out.append(job)
    return out


def fresher_feed(jobs):
    return [
        dict(job, city=normalize_city(job.get("city", "")))
        for job in dedupe(jobs)
        if is_fresher(job)
    ]


def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter jobs by city and role, returning newest posts first."""
    results = [
        dict(job, city=normalize_city(job.get("city", "")))
        for job in dedupe(jobs)
        if not fresher_only or is_fresher(job)
    ]

    if city and city.strip():
        wanted_city = normalize_city(city).casefold()
        results = [job for job in results if str(job.get("city", "")).casefold() == wanted_city]

    if role_contains and role_contains.strip():
        needle = role_contains.strip().casefold()
        results = [job for job in results if needle in str(job.get("title", "")).casefold()]

    return sorted(results, key=lambda job: str(job.get("posted_on", "")), reverse=True)
