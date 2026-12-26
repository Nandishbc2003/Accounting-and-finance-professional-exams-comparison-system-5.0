"""Validation helpers for bundled editable data."""

def validate_courses(rows):
    problems = []
    if len(rows) != 100:
        problems.append(f"Expected 100 courses, found {len(rows)}")
    ids = [r.get("id") for r in rows]
    if len(set(ids)) != len(ids):
        problems.append("Duplicate course id found")
    names = [r.get("name") for r in rows]
    if len(set(names)) != len(names):
        problems.append("Duplicate course name found")
    for r in rows:
        for field in ("name", "short_name", "category", "awarding_body", "official_url", "description"):
            if not str(r.get(field, "")).strip():
                problems.append(f"Missing {field} for {r.get('short_name','unknown')}")
    return problems

def data_summary(courses, topics, articles, subjects):
    return {
        "courses": len(courses),
        "categories": len({c.get("category") for c in courses}),
        "unique_topics": len({t.get("topic","").lower() for t in topics}),
        "article_search_links": len(articles),
        "course_subject_rows": len(subjects),
    }
