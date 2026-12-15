
import pulp


def optimize_production(profits, resource_constraints):
    """
    Maximize production profit while respecting resource constraints.
    """

    # Step 1: Validate inputs
    if not isinstance(profits, dict) or not profits:
        raise ValueError("Profits must be a non-empty dictionary.")

    if not isinstance(resource_constraints, dict):
        raise ValueError("Resource constraints must be a dictionary.")

    products = list(profits.keys())

    for product, profit in profits.items():
        if (
            not isinstance(profit, (int, float))
            or isinstance(profit, bool)
            or profit < 0
        ):
            raise ValueError(f"Invalid profit value for {product}.")

    for resource, constraint in resource_constraints.items():
        if not isinstance(constraint, dict):
            raise ValueError(f"Invalid constraint definition for {resource}.")

        if "limit" not in constraint or "usage" not in constraint:
            raise ValueError(f"Invalid constraint definition for {resource}.")

        if constraint["limit"] < 0:
            raise ValueError(f"Resource limit cannot be negative: {resource}.")

        for product in products:
            if product not in constraint["usage"]:
                raise ValueError(
                    f"Missing {product} usage for {resource}."
                )

            if constraint["usage"][product] < 0:
                raise ValueError(
                    f"Resource usage cannot be negative: {resource}."
                )

    # Step 2: Create optimization problem
    problem = pulp.LpProblem(
        "Production_Optimization",
        pulp.LpMaximize
    )

    # Step 3: Create decision variables individually
    production = {
        product: pulp.LpVariable(
            f"Production_{index}",
            lowBound=0,
            cat=pulp.LpInteger
        )
        for index, product in enumerate(products)
    }

    # Step 4: Define objective function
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
            f"Resource_Constraint_{len(problem.constraints)}"
        )

    # Step 6: Check CBC solver
    solver = pulp.COIN_CMD(msg=False)

    if not solver.available():
        raise RuntimeError(
            "CBC solver is unavailable. Check the PuLP CBC installation."
        )

    # Step 7: Solve
    problem.solve(solver)

    status = pulp.LpStatus[problem.status]

    # Step 8: Handle solution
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
        remaining_resources[resource] = constraint["limit"] - used

    # Step 9: Return results
    return {
        "status": status,
        "objective": "maximize_profit",
        "maximum_profit": round(pulp.value(problem.objective), 2),
        "production_plan": production_plan,
        "resource_usage": resource_usage,
        "remaining_resources": remaining_resources
    }
