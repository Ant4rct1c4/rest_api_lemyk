from typing import Dict, Any, Tuple, Optional


BOOK_STATUSES = ["available", "issued"]


def validate_book_data(data: Dict[str, Any]) -> Tuple[bool, Optional[str]]:
    if not isinstance(data, dict):
        return False, "Request body must be JSON object"

    required_fields = ["title", "author", "description", "status", "year"]

    for field in required_fields:
        if field not in data:
            return False, f"Field '{field}' is required"

    if not isinstance(data["title"], str) or len(data["title"].strip()) == 0:
        return False, "Title must be a non-empty string"

    if not isinstance(data["author"], str) or len(data["author"].strip()) == 0:
        return False, "Author must be a non-empty string"

    if not isinstance(data["description"], str) or len(data["description"].strip()) == 0:
        return False, "Description must be a non-empty string"

    if data["status"] not in BOOK_STATUSES:
        return False, "Status must be 'available' or 'issued'"

    if not isinstance(data["year"], int):
        return False, "Year must be an integer"

    if data["year"] < 1000 or data["year"] > 2100:
        return False, "Year must be between 1000 and 2100"

    return True, None