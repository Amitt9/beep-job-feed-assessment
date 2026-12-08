
import pytest

from jobfeed.feed import (
    normalize_city,
    min_years,
    is_fresher,
    dedupe,
    search,
)


# ---------- CITY NORMALIZATION ----------

@pytest.mark.parametrize(
    "city, expected",
    [
        ("bangalore", "Bengaluru"),
        ("Bangalore", "Bengaluru"),
        ("BANGALORE", "Bengaluru"),
        ("gurgaon", "Gurugram"),
        ("GURGAON", "Gurugram"),
        ("delhi", "New Delhi"),
        ("DELHI", "New Delhi"),
        ("navi mumbai", "Mumbai"),
        ("NAVI MUMBAI", "Mumbai"),
        ("PUNE", "Pune"),
        (" pune ", "Pune"),
        ("", ""),
        (None, None),
    ],
)
def test_normalize_city_edges(city, expected):
    assert normalize_city(city) == expected


# ---------- EXPERIENCE PARSING ----------

@pytest.mark.parametrize(
    "experience, expected",
    [
        ("0-2 yrs", 0),
        ("1-3 years", 1),
        ("2-5 years", 2),
        ("5+ years", 5),
        ("3 years", 3),
        ("Fresher", 0),
        ("Internship", 0),
        ("0.5-2 years", 0.5),
        ("No experience required", None),
        ("Not specified", None),
        ("", None),
        (None, None),
    ],
)
def test_min_years_edges(experience, expected):
    assert min_years(experience) == expected


# ---------- FRESHER CLASSIFICATION ----------

@pytest.mark.parametrize(
    "experience, expected",
    [
        ("0-2 yrs", True),
        ("1-3 years", True),
        ("5+ years", False),
        ("2-5 years", False),
        ("Fresher", True),
        ("Internship", True),
        ("3 years", False),
        ("Not specified", False),
    ],
)
def test_is_fresher_edges(experience, expected):
    assert is_fresher({"experience": experience}) == expected


# ---------- DUPLICATE DETECTION ----------

def test_dedupe_case_insensitive():
    jobs = [
        {
            "company": "Acme Labs",
            "title": "Data Analyst",
            "city": "Pune",
            "url": "https://x/1",
        },
        {
            "company": "ACME LABS",
            "title": "DATA ANALYST",
            "city": "PUNE",
            "url": "https://x/1?utm_source=feed",
        },
    ]

    assert len(dedupe(jobs)) == 1


def test_dedupe_city_aliases():
    jobs = [
        {"company": "A", "title": "Developer",
         "city": "Bangalore"},
        {"company": "A", "title": "Developer",
         "city": "Bengaluru"},
    ]

    assert len(dedupe(jobs)) == 1


def test_dedupe_keeps_different_jobs():
    jobs = [
        {"company": "A", "title": "Developer", "city": "Pune"},
        {"company": "A", "title": "Analyst", "city": "Pune"},
        {"company": "B", "title": "Developer", "city": "Pune"},
        {"company": "A", "title": "Developer", "city": "Mumbai"},
    ]

    assert len(dedupe(jobs)) == 4


# ---------- SEARCH FUNCTION ----------

@pytest.fixture
def sample_jobs():
    return [
        {
            "id": "1",
            "company": "Acme",
            "title": "Data Analyst",
            "city": "Pune",
            "experience": "0-2 yrs",
            "posted_on": "2026-11-20",
            "url": "https://example.com/1",
        },
        {
            "id": "2",
            "company": "Beta",
            "title": "Software Engineer",
            "city": "Mumbai",
            "experience": "2-5 years",
            "posted_on": "2026-11-25",
            "url": "https://example.com/2",
        },
        {
            "id": "3",
            "company": "Gamma",
            "title": "Senior Data Analyst",
            "city": "Pune",
            "experience": "5+ years",
            "posted_on": "2026-11-28",
            "url": "https://example.com/3",
        },
        {
            "id": "4",
            "company": "Delta",
            "title": "Junior Developer",
            "city": "Bangalore",
            "experience": "1-3 years",
            "posted_on": "2026-11-15",
            "url": "https://example.com/4",
        },
    ]


def test_search_default_returns_freshers(sample_jobs):
    result = search(sample_jobs)
    assert {j["id"] for j in result} == {"1", "4"}


def test_search_city_filter(sample_jobs):
    result = search(sample_jobs, city="Pune")
    assert {j["id"] for j in result} == {"1"}


def test_search_city_case_insensitive(sample_jobs):
    result = search(sample_jobs, city="PUNE")
    assert {j["id"] for j in result} == {"1"}


def test_search_city_alias(sample_jobs):
    result = search(sample_jobs, city="Bangalore")
    assert {j["id"] for j in result} == {"4"}


def test_search_role_case_insensitive(sample_jobs):
    result = search(sample_jobs, role_contains="ANALYST")
    assert {j["id"] for j in result} == {"1"}


def test_search_partial_role(sample_jobs):
    result = search(sample_jobs, role_contains="data")
    assert {j["id"] for j in result} == {"1"}


def test_search_combined_filters(sample_jobs):
    result = search(
        sample_jobs,
        city="Pune",
        role_contains="analyst",
    )
    assert {j["id"] for j in result} == {"1"}


def test_search_include_experienced_jobs(sample_jobs):
    result = search(sample_jobs, fresher_only=False)
    assert {j["id"] for j in result} == {"1", "2", "3", "4"}


def test_search_empty_city_and_role(sample_jobs):
    result = search(sample_jobs, city="", role_contains="")
    assert {j["id"] for j in result} == {"1", "4"}


def test_search_no_matching_city(sample_jobs):
    assert search(sample_jobs, city="Chennai") == []


def test_search_no_matching_role(sample_jobs):
    assert search(sample_jobs, role_contains="Astronaut") == []


def test_search_newest_first(sample_jobs):
    result = search(sample_jobs, fresher_only=False)
    dates = [j["posted_on"] for j in result]
    assert dates == sorted(dates, reverse=True)


def test_search_does_not_modify_original_jobs(sample_jobs):
    original_cities = [j["city"] for j in sample_jobs]

    search(sample_jobs)

    assert [j["city"] for j in sample_jobs] == original_cities
