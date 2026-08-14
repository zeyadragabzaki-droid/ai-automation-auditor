# ==========================================
# WORKFLOW MAP
# ==========================================


def create_workflow_map(
    workflow
):
    """
    Create a simple readable text representation
    of the workflow connections.
    """

    connections = workflow.get(
        "connections",
        {}
    )

    if not connections:

        return "No connection data available."

    lines = []

    for source_name, source_data in connections.items():

        main_connections = source_data.get(
            "main",
            []
        )

        targets = []

        for output_group in main_connections:

            for connection in output_group:

                target = connection.get(
                    "node"
                )

                if target:
                    targets.append(
                        target
                    )

        if targets:

            for target in targets:

                lines.append(
                    f"{source_name}  →  {target}"
                )

        else:

            lines.append(
                f"{source_name}  →  END"
            )

    return "\n".join(
        lines
    )