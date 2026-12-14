
def generate_recommendations(optimization_result, what_if_result=None):
    """
    Generate business recommendations from optimization results
    and optional What-if Analysis results.
    """

    if not isinstance(optimization_result, dict):
        raise ValueError("Invalid optimization result.")

    if optimization_result.get("status") != "Optimal":
        raise ValueError("A successful optimization result is required.")

    recommendations = []

    # --------------------------------------------------
    # 1. Analyze profit
    # --------------------------------------------------

    maximum_profit = optimization_result.get("maximum_profit", 0)

    recommendations.append({
        "category": "profit",
        "priority": "high",
        "title": "Review the optimal production plan",
        "description": (
            f"The current production plan can generate a maximum "
            f"profit of {maximum_profit}."
        )
    })

    # --------------------------------------------------
    # 2. Analyze resource utilization
    # --------------------------------------------------

    remaining_resources = optimization_result.get(
        "remaining_resources", {}
    )

    resource_usage = optimization_result.get("resource_usage", {})

    for resource, remaining in remaining_resources.items():

        if remaining == 0:
            recommendations.append({
                "category": "resource",
                "priority": "high",
                "title": f"{resource} is fully utilized",
                "description": (
                    f"All available {resource} is being used. "
                    "Consider evaluating whether increasing its "
                    "capacity could improve production and profit."
                )
            })

        elif remaining > 0:
            recommendations.append({
                "category": "resource",
                "priority": "medium",
                "title": f"{resource} has unused capacity",
                "description": (
                    f"{remaining} units of {resource} remain unused. "
                    "Evaluate whether this capacity can support "
                    "additional production."
                )
            })

    # --------------------------------------------------
    # 3. Analyze What-if results
    # --------------------------------------------------

    if what_if_result is not None:

        if what_if_result.get("status") == "completed":

            comparison = what_if_result.get("comparison", {})

            profit_difference = comparison.get(
                "profit_difference", 0
            )

            if profit_difference > 0:
                recommendations.append({
                    "category": "what_if",
                    "priority": "high",
                    "title": "Consider the modified scenario",
                    "description": (
                        f"The modified scenario increases profit by "
                        f"{profit_difference}. Consider evaluating "
                        "the feasibility and cost of implementing "
                        "this change."
                    )
                })

            elif profit_difference < 0:
                recommendations.append({
                    "category": "what_if",
                    "priority": "medium",
                    "title": "Review the modified scenario",
                    "description": (
                        f"The modified scenario reduces profit by "
                        f"{abs(profit_difference)}. Review the changed "
                        "resource limits before implementing it."
                    )
                })

            else:
                recommendations.append({
                    "category": "what_if",
                    "priority": "low",
                    "title": "No profit improvement detected",
                    "description": (
                        "The modified scenario does not change "
                        "the maximum achievable profit."
                    )
                })

            # Analyze changes in production quantities.
            production_changes = comparison.get(
                "production_changes", {}
            )

            for product, changes in production_changes.items():

                difference = changes.get("difference", 0)

                if difference > 0:
                    recommendations.append({
                        "category": "production",
                        "priority": "medium",
                        "title": f"Increase {product} production",
                        "description": (
                            f"The modified scenario increases "
                            f"{product} production by {difference} units."
                        )
                    })

                elif difference < 0:
                    recommendations.append({
                        "category": "production",
                        "priority": "medium",
                        "title": f"Reduce {product} production",
                        "description": (
                            f"The modified scenario reduces "
                            f"{product} production by "
                            f"{abs(difference)} units."
                        )
                    })

    # --------------------------------------------------
    # 4. Return recommendations
    # --------------------------------------------------

    return {
        "status": "completed",
        "total_recommendations": len(recommendations),
        "recommendations": recommendations
    }
