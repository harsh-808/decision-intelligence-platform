
from copy import deepcopy

from backend.optimization.optimizer import optimize_production


def run_what_if_analysis(profits, resource_constraints, resource_changes):
    """
    Compare the original optimization result with a modified scenario.

    resource_changes example:
    {"Labour": 120}
    """

    if not isinstance(resource_changes, dict) or not resource_changes:
        raise ValueError("Resource changes must be a non-empty dictionary.")

    # Run optimization using the original constraints.
    original_result = optimize_production(
        profits=profits,
        resource_constraints=resource_constraints
    )

    if original_result["status"] != "Optimal":
        return {
            "status": "failed",
            "message": "Original optimization could not find an optimal solution."
        }

    # Create a separate copy so the original constraints remain unchanged.
    modified_constraints = deepcopy(resource_constraints)

    # Apply the user's changes.
    for resource, new_limit in resource_changes.items():
        if resource not in modified_constraints:
            raise ValueError(f"Unknown resource: {resource}")

        if not isinstance(new_limit, (int, float)) or new_limit < 0:
            raise ValueError(f"Invalid resource limit for {resource}.")

        modified_constraints[resource]["limit"] = new_limit

    # Run optimization again with the modified constraints.
    modified_result = optimize_production(
        profits=profits,
        resource_constraints=modified_constraints
    )

    if modified_result["status"] != "Optimal":
        return {
            "status": "failed",
            "message": "Modified optimization could not find an optimal solution.",
            "original_result": original_result,
            "modified_result": modified_result
        }

    # Compare profits.
    profit_difference = (
        modified_result["maximum_profit"]
        - original_result["maximum_profit"]
    )

    # Compare production quantities.
    production_changes = {}

    for product, original_quantity in original_result["production_plan"].items():
        modified_quantity = modified_result["production_plan"][product]

        production_changes[product] = {
            "original_quantity": original_quantity,
            "modified_quantity": modified_quantity,
            "difference": modified_quantity - original_quantity
        }

    return {
        "status": "completed",
        "original_result": original_result,
        "modified_result": modified_result,
        "comparison": {
            "original_profit": original_result["maximum_profit"],
            "modified_profit": modified_result["maximum_profit"],
            "profit_difference": round(profit_difference, 2),
            "production_changes": production_changes
        }
    }
