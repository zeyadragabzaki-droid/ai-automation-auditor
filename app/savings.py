# ==========================================
# AI AUTOMATION AUDITOR - SAVINGS
# ==========================================


def calculate_savings(
    issues,
    monthly_executions,
    cost_per_ai_call,
    ai_node_count=0,
    ai_chain_count=0
):
    """
    Calculate estimated monthly AI savings.

    Parameters:
        issues:
            List of detected workflow issues.

        monthly_executions:
            Number of workflow executions per month.

        cost_per_ai_call:
            Estimated cost of one AI request.

        ai_node_count:
            Number of AI nodes in the workflow.

        ai_chain_count:
            Number of direct AI -> AI connections.
    """

    # ==========================================
    # SAFETY
    # ==========================================

    monthly_executions = max(
        0,
        int(monthly_executions)
    )

    cost_per_ai_call = max(
        0.0,
        float(cost_per_ai_call)
    )

    ai_node_count = max(
        0,
        int(ai_node_count)
    )

    ai_chain_count = max(
        0,
        int(ai_chain_count)
    )

    # ==========================================
    # NO AI NODES
    # ==========================================

    if ai_node_count == 0:

        return {
            "current_monthly_cost": 0.0,
            "optimized_monthly_cost": 0.0,
            "estimated_savings": 0.0,
            "savings_percentage": 0.0,
            "current_ai_calls": 0,
            "optimized_ai_calls": 0
        }

    # ==========================================
    # CURRENT AI CALLS
    # ==========================================

    current_ai_calls = ai_node_count

    # ==========================================
    # POTENTIAL REDUCTION
    # ==========================================
    #
    # Example:
    #
    # AI 1 -> AI 2
    #
    # Current:
    # 2 calls
    #
    # Potential:
    # 1 call
    #
    # Therefore:
    # reduction = 1
    #
    # ==========================================

    potential_reduction = min(
        ai_chain_count,
        max(0, ai_node_count - 1)
    )

    # ==========================================
    # OPTIMIZED CALLS
    # ==========================================

    optimized_ai_calls = max(
        1,
        current_ai_calls - potential_reduction
    )

    # ==========================================
    # CURRENT COST
    # ==========================================

    current_monthly_cost = (
        monthly_executions
        * current_ai_calls
        * cost_per_ai_call
    )

    # ==========================================
    # OPTIMIZED COST
    # ==========================================

    optimized_monthly_cost = (
        monthly_executions
        * optimized_ai_calls
        * cost_per_ai_call
    )

    # ==========================================
    # SAVINGS
    # ==========================================

    estimated_savings = (
        current_monthly_cost
        - optimized_monthly_cost
    )

    # ==========================================
    # SAVINGS %
    # ==========================================

    if current_monthly_cost > 0:

        savings_percentage = (
            estimated_savings
            / current_monthly_cost
        ) * 100

    else:

        savings_percentage = 0.0

    # ==========================================
    # RETURN RESULT
    # ==========================================

    return {
        "current_monthly_cost": round(
            current_monthly_cost,
            2
        ),

        "optimized_monthly_cost": round(
            optimized_monthly_cost,
            2
        ),

        "estimated_savings": round(
            estimated_savings,
            2
        ),

        "savings_percentage": round(
            savings_percentage,
            1
        ),

        "current_ai_calls": current_ai_calls,

        "optimized_ai_calls": optimized_ai_calls
    }# ==========================================
# AI AUTOMATION AUDITOR - SAVINGS
# ==========================================


def _get_ai_optimization_opportunities(issues):
    """
    Extract AI consolidation opportunities from detected issues.
    """

    opportunities = []

    for issue in issues or []:

        if issue.get("title") != "Potential AI consolidation":
            continue

        first_node = issue.get("first_node")
        second_node = issue.get("second_node")

        if not first_node or not second_node:
            continue

        opportunities.append({
            "first": first_node,
            "second": second_node
        })

    return opportunities


def _calculate_optimized_ai_calls(
    ai_node_count,
    opportunities
):
    """
    Estimate optimized AI calls from the actual AI consolidation
    opportunities detected by the optimization engine.

    The calculation avoids double-counting overlapping chains.

    Example:

        AI 1 -> AI 2 -> AI 3

        Current: 3 calls
        Optimized: 1 call

    The two detected connections represent one connected
    optimization group, so the reduction is 2 calls.
    """

    if ai_node_count <= 0:
        return 0

    if not opportunities:
        return ai_node_count

    # Build groups of AI nodes connected by consolidation opportunities.
    groups = []

    for opportunity in opportunities:

        first = opportunity["first"]
        second = opportunity["second"]

        matching_groups = []

        for index, group in enumerate(groups):

            if first in group or second in group:
                matching_groups.append(index)

        if not matching_groups:

            groups.append({
                first,
                second
            })

        else:

            merged_group = {
                first,
                second
            }

            for index in reversed(matching_groups):
                merged_group.update(groups[index])
                groups.pop(index)

            groups.append(merged_group)

    # Each connected optimization group can potentially become
    # one AI operation.
    reduction = sum(
        max(0, len(group) - 1)
        for group in groups
    )

    return max(
        1,
        ai_node_count - reduction
    )


def calculate_savings(
    issues,
    monthly_executions,
    cost_per_ai_call,
    ai_node_count=0,
    ai_chain_count=0
):
    """
    Calculate estimated monthly AI savings.

    Parameters:
        issues:
            List of detected workflow issues.

        monthly_executions:
            Number of workflow executions per month.

        cost_per_ai_call:
            Estimated cost of one AI request.

        ai_node_count:
            Number of AI nodes in the workflow.

        ai_chain_count:
            Number of direct AI -> AI connections.

        ai_chain_count is kept for backward compatibility.
        The optimization calculation now prefers the actual
        AI consolidation opportunities stored inside issues.
    """

    # ==========================================
    # SAFETY
    # ==========================================

    monthly_executions = max(
        0,
        int(monthly_executions)
    )

    cost_per_ai_call = max(
        0.0,
        float(cost_per_ai_call)
    )

    ai_node_count = max(
        0,
        int(ai_node_count)
    )

    ai_chain_count = max(
        0,
        int(ai_chain_count)
    )

    # ==========================================
    # NO AI NODES
    # ==========================================

    if ai_node_count == 0:

        return {
            "current_monthly_cost": 0.0,
            "optimized_monthly_cost": 0.0,
            "estimated_savings": 0.0,
            "savings_percentage": 0.0,
            "current_ai_calls": 0,
            "optimized_ai_calls": 0,
            "ai_call_reduction": 0,
            "optimization_opportunities": 0
        }

    # ==========================================
    # CURRENT AI CALLS
    # ==========================================

    current_ai_calls = ai_node_count

    # ==========================================
    # AI OPTIMIZATION OPPORTUNITIES
    # ==========================================

    optimization_opportunities = (
        _get_ai_optimization_opportunities(
            issues
        )
    )

    # ==========================================
    # OPTIMIZED AI CALLS
    # ==========================================

    if optimization_opportunities:

        optimized_ai_calls = (
            _calculate_optimized_ai_calls(
                ai_node_count,
                optimization_opportunities
            )
        )

    else:

        # Backward-compatible fallback for workflows where
        # the caller only provides the AI chain count.
        potential_reduction = min(
            ai_chain_count,
            max(0, ai_node_count - 1)
        )

        optimized_ai_calls = max(
            1,
            current_ai_calls - potential_reduction
        )

    # ==========================================
    # CALL REDUCTION
    # ==========================================

    ai_call_reduction = max(
        0,
        current_ai_calls - optimized_ai_calls
    )

    # ==========================================
    # CURRENT COST
    # ==========================================

    current_monthly_cost = (
        monthly_executions
        * current_ai_calls
        * cost_per_ai_call
    )

    # ==========================================
    # OPTIMIZED COST
    # ==========================================

    optimized_monthly_cost = (
        monthly_executions
        * optimized_ai_calls
        * cost_per_ai_call
    )

    # ==========================================
    # SAVINGS
    # ==========================================

    estimated_savings = (
        current_monthly_cost
        - optimized_monthly_cost
    )

    # ==========================================
    # SAVINGS %
    # ==========================================

    if current_monthly_cost > 0:

        savings_percentage = (
            estimated_savings
            / current_monthly_cost
        ) * 100

    else:

        savings_percentage = 0.0

    # ==========================================
    # RETURN RESULT
    # ==========================================

    return {
        "current_monthly_cost": round(
            current_monthly_cost,
            2
        ),

        "optimized_monthly_cost": round(
            optimized_monthly_cost,
            2
        ),

        "estimated_savings": round(
            estimated_savings,
            2
        ),

        "savings_percentage": round(
            savings_percentage,
            1
        ),

        "current_ai_calls": current_ai_calls,

        "optimized_ai_calls": optimized_ai_calls,

        "ai_call_reduction": ai_call_reduction,

        "optimization_opportunities": len(
            optimization_opportunities
        )
    }