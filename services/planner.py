"""Study planner and calendar export."""
from datetime import date, timedelta

def allocate_hours(subjects, total_hours):
    subjects = [s for s in subjects if str(s).strip()]
    if not subjects:
        return []
    weights = [3 if i < 3 else 2 if i < 6 else 1 for i in range(len(subjects))]
    total_w = sum(weights)
    return [(s, round(total_hours * w / total_w, 1)) for s, w in zip(subjects, weights)]

def weekly_plan(subject_hours, hours_per_week, start=None):
    start = start or date.today()
    rows = []
    week = 1
    remaining = [(s, float(h)) for s, h in subject_hours]
    while remaining and week <= 260:
        capacity = float(hours_per_week)
        done = []
        new_remaining = []
        for subject, hours in remaining:
            if capacity <= 0:
                new_remaining.append((subject, hours))
            elif hours <= capacity:
                done.append(f"{subject} ({hours:g}h)")
                capacity -= hours
            else:
                done.append(f"{subject} ({capacity:g}h)")
                new_remaining.append((subject, round(hours - capacity, 1)))
                capacity = 0
        rows.append({
            "week": week,
            "week_start": (start + timedelta(days=(week - 1) * 7)).isoformat(),
            "focus": "; ".join(done),
            "planned_hours": hours_per_week,
        })
        remaining = new_remaining
        week += 1
    return rows

def make_ics(events):
    """events: list of dicts with title, date (YYYY-MM-DD), description."""
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Nexus NeuroMorphSim//EN"]
    for i, e in enumerate(events, 1):
        d = str(e.get("date", "")).replace("-", "")
        if len(d) != 8:
            continue
        lines += ["BEGIN:VEVENT", f"UID:nexus-{i}@local", f"DTSTART;VALUE=DATE:{d}",
                  f"SUMMARY:{e.get('title','Study event')}",
                  f"DESCRIPTION:{e.get('description','')}", "END:VEVENT"]
    lines.append("END:VCALENDAR")
    return "\n".join(lines)
