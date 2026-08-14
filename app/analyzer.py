import json

from app.rules import (
    analyze_workflow,
    generate_recommendations
)

from app.scorer import (
    calculate_score,
    calculate_category_scores
)


def main():

    # Load workflow
    with open(
        "test_workflow.json",
        "r",
        encoding="utf-8"
    ) as file:

        workflow = json.load(file)

    # Analyze workflow
    issues = analyze_workflow(workflow)

    # Calculate scores
    overall_score = calculate_score(issues)

    category_scores = calculate_category_scores(
        issues
    )

    # Generate recommendations
    recommendations = generate_recommendations(
        issues
    )

    # ==============================
    # AUDIT REPORT
    # ==============================

    print("\n")
    print("=" * 50)
    print("        AI AUTOMATION AUDIT")
    print("=" * 50)

    print()

    print(
        f"Workflow: {workflow.get('name')}"
    )

    print(
        f"Overall Score: {overall_score}/100"
    )

    print()

    # ==============================
    # CATEGORY SCORES
    # ==============================

    print("CATEGORY SCORES")
    print("-" * 30)

    for category, score in category_scores.items():

        formatted_category = category.replace(
            "_",
            " "
        ).title()

        print(
            f"{formatted_category}: {score}/100"
        )

    print()

    # ==============================
    # ISSUES
    # ==============================

    print("ISSUES")
    print("-" * 30)

    print(
        f"Total Issues: {len(issues)}"
    )

    print()

    for index, issue in enumerate(
        issues,
        start=1
    ):

        print(
            f"{index}. "
            f"[{issue['severity'].upper()}] "
            f"{issue['title']}"
        )

        print(
            f"   {issue['description']}"
        )

        print(
            f"   Category: "
            f"{issue['category']}"
        )

        print()

    # ==============================
    # RECOMMENDATIONS
    # ==============================

    print("RECOMMENDATIONS")
    print("-" * 30)

    if not recommendations:

        print(
            "No recommendations available."
        )

    else:

        for index, recommendation in enumerate(
            recommendations,
            start=1
        ):

            print(
                f"{index}. "
                f"[{recommendation['priority'].upper()}] "
                f"{recommendation['title']}"
            )

            print(
                f"   Recommendation: "
                f"{recommendation['recommendation']}"
            )

            print(
                f"   Impact: "
                f"{recommendation['impact']}"
            )

            print()

    print("=" * 50)
    print()


if __name__ == "__main__":
    main()