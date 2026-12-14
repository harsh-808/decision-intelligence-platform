import pulp


def optimize_production(profits, resource_constraints):
    """
    Find the production quantities that maximize total profit
    without exceeding available resources.

    Parameters
    ----------
    profits : dict
        Profit per unit of each product.

        Example:
        {
            "Product_A": 40,
            "Product_B": 30
        }

    resource_constraints : dict
        Available resource limits and the quantity consumed
        by each product.

        Example:
        {
            "Labour": {
                "limit": 100,
                "usage": {
                    "Product_A": 2,
                    "Product_B": 1
                }
            }
        }
    """

    # Step 1: Validate inputs
    if not isinstance(profits, dict) or not profits:
        raise ValueError("Profits must be a non-empty dictionary.")

    if not isinstance(resource_constraints, dict):
        raise ValueError("Resource constraints must be a dictionary.")

    products = list(profits.keys())

    for product, profit in profits.items():
        if not isinstance(profit, (int, float)) or profit < 0:
            raise ValueError(
                f"Invalid profit value for {product}."
            )

    for resource, constraint in resource_constraints.items():
        if "limit" not in constraint or "usage" not in constraint:
            raise ValueError(
                f"Invalid constraint definition for {resource}."
            )

        if constraint["limit"] < 0:
            raise ValueError(
                f"Resource limit cannot be negative: {resource}."
            )

        for product in products:
            if product not in constraint["usage"]:
                raise ValueError(
                    f"Missing {product} usage for {resource}."
                )

            if constraint["usage"][product] < 0:
                raise ValueError(
                    f"Resource usage cannot be negative: {resource}."
                )

    # Step 2: Create the optimization problem
    problem = pulp.LpProblem(
        "Production_Optimization",
        pulp.LpMaximize
    )

    # Step 3: Create decision variables
    # Each variable represents the number of units to produce.
    production = pulp.LpVariable.dicts(
        "Production",
        products,
        lowBound=0,
        cat=pulp.LpInteger
    )

    # Step 4: Define the objective function
    # Maximize total profit.
    problem += pulp.lpSum(
        profits[product] * production[product]
        for product in products
    )

    # Step 5: Add resource constraints
    for resource, constraint in resource_constraints.items():

        problem += (
            pulp.lpSum(
                constraint["usage"][product] * production[product]
                for product in products
            )
            <= constraint["limit"],
            f"{resource}_Constraint"
        )

    # Step 6: Find an available CBC solver
    solver = pulp.COIN_CMD(msg=False)

    if not solver.available():
        raise RuntimeError(
            "CBC solver is unavailable. Install it using: "
            'uv add "pulp[cbc]"'
        )

    # Step 7: Solve the optimization problem
    problem.solve(solver)

    status = pulp.LpStatus[problem.status]

    # Step 8: Handle the solution
    if status != "Optimal":
        return {
            "status": status,
            "message": "An optimal solution could not be found."
        }

    production_plan = {
        product: int(pulp.value(production[product]))
        for product in products
    }

    resource_usage = {}
    remaining_resources = {}

    for resource, constraint in resource_constraints.items():

        used = sum(
            constraint["usage"][product] * production_plan[product]
            for product in products
        )

        resource_usage[resource] = used
        remaining_resources[resource] = (
            constraint["limit"] - used
        )

    # Step 9: Return the optimization results
    return {
        "status": status,
        "objective": "maximize_profit",
        "maximum_profit": round(pulp.value(problem.objective), 2),
        "production_plan": production_plan,
        "resource_usage": resource_usage,
        "remaining_resources": remaining_resources
    }
