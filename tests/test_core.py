import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from core.eligibility import check_eligibility, registration_checklist
from core.scoring import rank_courses, recommendation_score
from core.validation import validate_courses
from services.catalogue import load_all
from services.fees import convert, monthly_saving, total_cost
from services.planner import allocate_hours, make_ics, weekly_plan
from services.search_links import search_links


def test_catalogue_has_100_unique_courses():
    data = load_all()
    courses = data["courses"].to_dict("records")
    assert len(courses) == 100
    assert validate_courses(courses) == []
    assert data["courses"]["category"].nunique() == 10


def test_topics_and_links_are_unique_and_large():
    data = load_all()
    assert len(data["topics"]) >= 1000
    assert data["topics"]["topic"].str.lower().nunique() == len(data["topics"])
    assert len(data["articles"]) == 1200
    assert len(data["subjects"]) == 1000


def test_feature_audit_has_70_implemented_features():
    data = load_all()
    implemented = data["features"][data["features"]["status"] == "In revised zip"]
    assert len(implemented) >= 70


def test_recommendation_score_and_ranking():
    data = load_all()
    courses = data["courses"].to_dict("records")
    score, reasons = recommendation_score(courses[0], {"budget": 3, "india": 3, "global": 3,
                                                       "ease": 2, "category": 3, "role": 3})
    assert 0 <= score <= 100
    assert reasons
    ranked = rank_courses(courses, {"budget": 5, "india": 5, "global": 1, "ease": 3,
                                    "category": 3, "role": 3}, top_n=5)
    assert len(ranked) == 5
    assert ranked[0]["score"] >= ranked[-1]["score"]


def test_eligibility_and_checklist():
    course = {"min_education": "Graduate", "level": "Professional", "name": "Test", "awarding_body": "Body"}
    status, messages = check_eligibility(course, "Graduate", 2)
    assert "Likely" in status
    assert messages
    assert len(registration_checklist(course)) >= 10


def test_fees_planner_and_links():
    total, parts = total_cost(registration=100, exam_per_paper=50, papers=4, tuition=200)
    assert total == 500
    assert parts["Exam fees"] == 200
    assert monthly_saving(1200, 12) == 100
    assert convert(8300, 83) == 100
    allocation = allocate_hours(["Accounting", "Tax", "Law"], 300)
    assert round(sum(h for _, h in allocation)) == 300
    plan = weekly_plan(allocation, 10)
    assert plan
    ics = make_ics([{"title": "Exam", "date": "2027-05-01", "description": "Test"}])
    assert "BEGIN:VEVENT" in ics
    links = search_links("Chartered Accountant India", "CA India", "https://www.icai.org")
    assert len(links) == 12
    assert links["Official website"].startswith("https://")
