"""Clickable external search links. The app does not scrape websites."""
from urllib.parse import quote_plus

def search_links(course_name, short_name="", official_url=""):
    base = f"{course_name} {short_name}".strip()
    return {
        "Official website": official_url,
        "Google search": "https://www.google.com/search?q=" + quote_plus(base),
        "Google News": "https://news.google.com/search?q=" + quote_plus(base),
        "Articles and guides": "https://www.google.com/search?q=" + quote_plus(base + " guide article career scope"),
        "Syllabus PDF": "https://www.google.com/search?q=" + quote_plus(base + " syllabus subjects pdf"),
        "Fees official": "https://www.google.com/search?q=" + quote_plus(base + " fees official"),
        "Eligibility and exemptions": "https://www.google.com/search?q=" + quote_plus(base + " eligibility exemptions official"),
        "Exam dates official": "https://www.google.com/search?q=" + quote_plus(base + " exam dates official"),
        "Pass rate": "https://www.google.com/search?q=" + quote_plus(base + " pass rate result"),
        "Salary India": "https://www.google.com/search?q=" + quote_plus(short_name + " salary India per annum"),
        "Jobs India": "https://www.google.com/search?q=" + quote_plus(short_name + " jobs India"),
        "YouTube lectures": "https://www.youtube.com/results?search_query=" + quote_plus(base + " explained lecture"),
    }
