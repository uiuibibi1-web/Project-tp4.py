"""Project 5: Blood donation management app - project control tool."""

from datetime import date, timedelta


project = {
    "name": "Blood donation management app",
    "start": date(2027, 2, 1),
    "deadline": date(2027, 4, 24),
    "budget_cap": 350_000,
    "tolerance": 8,  # percent, because Cost is the Accept criterion
    "deliverables": [  # (name, days, cost in DA), in order
        ("Needs analysis", 10, 35_000),
        ("Donors and blood types database", 14, 55_000),
        ("Donation appointment module", 22, 85_000),
        ("Stock and alerts module", 16, 60_000),
        ("Testing and training", 12, 40_000),
    ],
    "excluded": [
        "donor rewards program",
        "hospital stock exchange",
        "mobile application",
    ],
    "priorities": {
        "Schedule": "Constrain",
        "Scope": "Enhance",
        "Cost": "Accept",
    },
    "justifications": {
        "Schedule": "The campaign starts on 24 April 2027 and the system "
                    "must be ready that day.",
        "Scope": "The regional blood centre wants as many functions as "
                 "possible.",
        "Cost": "The regional blood centre accepts a budget overrun of up "
                "to 8% of the cap.",
    },
    "values": {
        "size": 3,
        "importance": 4,
        "novelty": 3,
        "integration": 3,
        "resource_constraint": 3,
    },
    "requests": [
        {
            "id": "CR1",
            "title": "Add a donor eligibility questionnaire",
            "feature": "eligibility questionnaire",
            "days": 6,
            "cost": 30_000,
            "adds_scope": True,
        },
        {
            "id": "CR2",
            "title": "Send SMS reminders to donors",
            "feature": "SMS reminders",
            "days": 5,
            "cost": 120_000,
            "adds_scope": True,
        },
        {
            "id": "CR3",
            "title": "Add a donor rewards program",
            "feature": "donor rewards program",
            "days": 14,
            "cost": 60_000,
            "adds_scope": True,
        },
        {
            "id": "CR4",
            "title": "Add statistics per blood type",
            "feature": "blood type statistics",
            "days": 11,
            "cost": 20_000,
            "adds_scope": True,
        },
    ],
}

def check_budget(proj):
    """Return (total cost, remaining amount, status)."""
    total = sum(cost for _, _, cost in proj["deliverables"])
    remaining = proj["budget_cap"] - total
    status = "within budget" if remaining >= 0 else "over budget"
    return total, remaining, status


def check_schedule(proj):
    """Return (end date, margin in days, status)."""
    duration = sum(days for _, days, _ in proj["deliverables"])
    end = proj["start"] + timedelta(days=duration)
    margin = (proj["deadline"] - end).days
    status = "on time" if margin >= 0 else "late"
    return end, margin, status


def validate_matrix(priorities):
    """Return the list of errors (empty if the matrix is valid)."""
    criteria = ("Scope", "Schedule", "Cost")
    levels = ("Constrain", "Enhance", "Accept")
    errors = [
        f"{c}: missing or unknown value"
        for c in criteria if priorities.get(c) not in levels
    ]
    given = [priorities[c] for c in criteria if priorities.get(c) in levels]
    if len(given) != len(set(given)):
        errors.append("Two criteria have the same value")
    if priorities.get("Scope") == "Accept":
        errors.append("Scope cannot be Accept")
    return errors


def evaluate_change_request(proj, request):
    """Return (decision, reason) by applying the tests in order."""
    errors = validate_matrix(proj["priorities"])
    if errors:
        return "Invalid", "; ".join(errors)

    excluded = {item.strip().lower() for item in proj["excluded"]}
    feature = request["feature"].strip().lower()
    if feature in excluded:
        return "Rejected", f"'{request['feature']}' is an excluded feature"

    base_cost, _, _ = check_budget(proj)
    base_end, _, _ = check_schedule(proj)
    new_cost = base_cost + request["cost"]
    new_end = base_end + timedelta(days=request["days"])

    deadline, cap = proj["deadline"], proj["budget_cap"]
    tolerance = proj["tolerance"]
    role = {level: name for name, level in proj["priorities"].items()}

    broken = {
        "Scope": (request["adds_scope"], "the request adds scope"),
        "Schedule": (
            new_end > deadline,
            f"new end date {new_end} is after {deadline}",
        ),
        "Cost": (
            new_cost > cap,
            f"new cost {new_cost:,} DA is above {cap:,} DA",
        ),
    }
    failed, why = broken[role["Constrain"]]
    if failed:
        return "Rejected", f"{role['Constrain']} constraint broken: {why}"

    accept_criterion = role["Accept"]
    if accept_criterion == "Cost":
        max_cost = cap * (100 + tolerance) / 100
        if new_cost > max_cost:
            return (
                "Deferred",
                f"Cost tolerance exceeded: new cost {new_cost:,} DA "
                f"is above {max_cost:,.0f} DA",
            )
    elif accept_criterion == "Schedule":
        allowed_days = max(0, (deadline - proj["start"]).days)
        extra_days = round(allowed_days * tolerance / 100)
        last_date = deadline + timedelta(days=extra_days)
        if new_end > last_date:
            return (
                "Deferred",
                f"Schedule tolerance exceeded: new end date {new_end} "
                f"is after {last_date}",
            )

    worse = {
        "Schedule": request["days"] > 0,
        "Cost": request["cost"] > 0,
        "Scope": False,
    }
    if worse[role["Enhance"]]:
        return "Deferred", f"{role['Enhance']} (Enhance) gets worse"

    return "Accepted", (
        f"all tests passed (end {new_end}, cost {new_cost:,} DA)"
    )


def choose_structure(values):
    """Return (best structure, scores)."""
    size, integration = values["size"], values["integration"]
    novelty, resource = values["novelty"], values["resource_constraint"]
    scores = {
        "Matrix": integration + novelty + resource,
        "Dedicated team": size + values["importance"] + (6 - resource),
        "Functional": (6 - size) + (6 - integration) + (6 - novelty),
    }
    return max(scores, key=scores.get), scores

def show_budget(proj=project):
    total, remaining, status = check_budget(proj)
    for name, _, cost in proj["deliverables"]:
        print(f"  {name:<34}{cost:>10,} DA")
    print("  " + "-" * 47)
    print(f"  {'Total':<34}{total:>10,} DA")
    print(f"  {'Remaining':<34}{remaining:>10,} DA")
    print(f"  Status: {status}")


def show_schedule(proj=project):
    current = proj["start"]
    for name, days, _ in proj["deliverables"]:
        finish = current + timedelta(days=days)
        print(f"  {name:<34}{days:>3} days  {current} -> {finish}")
        current = finish
    end, margin, status = check_schedule(proj)
    print(f"  End date: {end} | Margin: {margin} days | Status: {status}")


def show_matrix(proj=project):
    for criterion, level in proj["priorities"].items():
        print(f"  {criterion:<9}: {level}")
        print(f"             {proj['justifications'][criterion]}")
    errors = validate_matrix(proj["priorities"])
    print("  Matrix is valid" if not errors else f"  Errors: {errors}")


def show_requests(proj=project):
    for request in proj["requests"]:
        decision, reason = evaluate_change_request(proj, request)
        print(f"  {request['id']} - {request['title']}")
        print(f"      {decision}: {reason}")


def show_structure(proj=project):
    best, scores = choose_structure(proj["values"])
    for name, score in scores.items():
        print(f"  {name:<15}{score:>3}  {'#' * score}")
    print(f"  Recommended structure: {best}")



def main():
    actions = {
        "1": ("Check the budget", lambda: show_budget(project)),
        "2": ("Check the schedule", lambda: show_schedule(project)),
        "3": ("Validate the priority matrix", lambda: show_matrix(project)),
        "4": ("Evaluate the change requests", lambda: show_requests(project)),
        "5": ("Recommend an organizational structure", lambda: show_structure(project)),
    }
    while True:
        print("\n===== PROJECT CONTROL MENU =====")
        for key, (label, _) in actions.items():
            print(f"{key}. {label}")
        print("0. Quit")
        try:
            choice = input("Your choice: ").strip()
        except (EOFError, KeyboardInterrupt):
            choice = "0"
        if choice == "0":
            print("Goodbye!")
            break
        if choice in actions:
            actions[choice][1]()
        else:
            print("Invalid choice, please enter a number from 0 to 5.")


if __name__ == "__main__":
    main()
