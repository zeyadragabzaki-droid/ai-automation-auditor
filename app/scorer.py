def calculate_score(issues):
    score = 100

    penalties = {
        "critical": 15,
        "warning": 7,
        "info": 2
    }

    for issue in issues:
        severity = issue.get("severity", "info")
        score -= penalties.get(severity, 0)

    return max(score, 0)


def calculate_category_scores(issues):
    scores = {
        "efficiency": 100,
        "cost": 100,
        "reliability": 100,
        "security": 100,
        "ai_optimization": 100
    }

    penalties = {
        "critical": 15,
        "warning": 7,
        "info": 2
    }

    for issue in issues:
        category = issue.get("category")
        severity = issue.get("severity", "info")

        if category in scores:
            scores[category] -= penalties.get(severity, 0)

    for category in scores:
        scores[category] = max(scores[category], 0)

    return scores