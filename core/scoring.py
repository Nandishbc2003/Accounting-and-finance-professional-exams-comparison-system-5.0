"""Scoring and recommendation logic. Pure Python, easy to test."""

COST_SCORE = {"Low": 5, "Low to Medium": 4, "Medium": 3, "Medium to High": 2, "High to Very High": 1}

def recommendation_score(course, weights, preferred_category="", preferred_role=""):
    """Return (score_0_100, reasons list). Course is a dict-like row."""
    parts = {}
    parts["budget"] = COST_SCORE.get(str(course.get("cost_band", "Medium")), 3)
    parts["india"] = float(course.get("india_relevance_1_5", 3))
    parts["global"] = float(course.get("global_mobility_1_5", 3))
    parts["ease"] = 6 - float(course.get("difficulty_1_5", 3))
    parts["category"] = 5 if preferred_category and course.get("category") == preferred_category else 3
    roles = str(course.get("target_roles", "")).lower()
    parts["role"] = 5 if preferred_role and preferred_role.lower() in roles else 3
    total_w = sum(max(0, float(weights.get(k, 0))) for k in parts)
    if total_w == 0:
        return 0.0, ["All weights are zero, increase at least one weight."]
    raw = sum(parts[k] * max(0, float(weights.get(k, 0))) for k in parts) / total_w
    score = round((raw / 5) * 100, 1)
    reasons = []
    if parts["budget"] >= 4: reasons.append("Lower relative cost band")
    if parts["india"] >= 4: reasons.append("Strong India relevance")
    if parts["global"] >= 4: reasons.append("Strong global mobility")
    if parts["ease"] >= 3: reasons.append("Comparatively manageable difficulty")
    if parts["category"] == 5: reasons.append("Matches preferred category")
    if parts["role"] == 5: reasons.append("Matches preferred role")
    if not reasons: reasons.append("Balanced across selected weights")
    return score, reasons

def rank_courses(courses, weights, preferred_category="", preferred_role="", top_n=10):
    ranked = []
    for c in courses:
        score, reasons = recommendation_score(c, weights, preferred_category, preferred_role)
        ranked.append({**dict(c), "score": score, "reasons": "; ".join(reasons)})
    ranked.sort(key=lambda x: x["score"], reverse=True)
    return ranked[:top_n]
