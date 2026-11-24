# This file holds all the required json objects based on individual categories
# Why ? because every form from kbhc differs thats why we need these validations

ORIGINS = ["plant", "animal", "synthetic"]

# Required top-level keys per category (from the KBHC forms)
REQUIRED_KEYS = {
    "food_processing": ["products_description", "products", "retail_outlets", "declaration"],
    "restaurant": ["food_description", "ingredients", "declaration"],
    "catering": ["is_hospital", "facility_type", "muslim_staff_count",
                 "food_description", "ingredients", "declaration"],
    "butchery": ["local_authority_license_no", "supplier_returns", "declaration"],
}


def check_ingredients(items, label, errors):
    if not isinstance(items, list) or not items:
        errors.append(f"{label}: add at least one ingredient.")
        return
    for i, item in enumerate(items, start=1):
        if not isinstance(item, dict):
            errors.append(f"{label} #{i}: invalid entry.")
            continue
        if not item.get("name"):
            errors.append(f"{label} #{i}: name is required.")
        if item.get("origin") not in ORIGINS:
            errors.append(f"{label} #{i}: origin must be one of {ORIGINS}.")
        if not item.get("supplier"):
            errors.append(f"{label} #{i}: supplier is required.")


def check_declaration(decl, errors):
    if not isinstance(decl, dict):
        errors.append("declaration: invalid.")
        return
    for key in ["name", "position", "date_signed"]:
        if not decl.get(key):
            errors.append(f"declaration: {key} is required.")
    if decl.get("accepted_terms") is not True:
        errors.append("declaration: you must accept the terms.")


def validate_form_data(category, data):
    """Returns a list of error messages. Empty list means valid."""
    errors = []

    if not isinstance(data, dict):
        return ["form_data must be a JSON object."]

    # 1. Required keys
    for key in REQUIRED_KEYS[category]:
        if data.get(key) in (None, "", [], {}):
            errors.append(f"{key} is required.")
    if errors:
        return errors   # no point checking deeper until the basics are there

    # 2. Deeper checks
    check_declaration(data["declaration"], errors)

    if category == "food_processing":
        if not isinstance(data["products"], list):
            errors.append("products must be a list.")
        else:
            for i, product in enumerate(data["products"], start=1):
                if not product.get("name"):
                    errors.append(f"product #{i}: name is required.")
                check_ingredients(product.get("ingredients"), f"product #{i} ingredient", errors)

    elif category in ("restaurant", "catering"):
        check_ingredients(data["ingredients"], "ingredient", errors)

    elif category == "butchery":
        returns = data["supplier_returns"]
        if not isinstance(returns, dict):
            errors.append("supplier_returns must be an object.")
        elif not any(returns.values()):
            errors.append("supplier_returns: add at least one supplier.")

    return errors