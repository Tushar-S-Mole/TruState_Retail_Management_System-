from datetime import date
from math import ceil
from typing import Any, Dict, Iterable, List, Optional


class QueryValidationError(ValueError):
    """Raised when request parameters are invalid."""


def _validate_range(min_value: Optional[int], max_value: Optional[int], label: str):
    if min_value is not None and max_value is not None and min_value > max_value:
        raise QueryValidationError(f"Invalid {label}: min cannot exceed max.")


def _parse_date(value: Optional[str]) -> Optional[date]:
    if not value:
        return None
    try:
        return date.fromisoformat(value)
    except Exception:
        raise QueryValidationError("Dates must use ISO format YYYY-MM-DD.")


def _apply_search(items: Iterable[Dict[str, Any]], term: Optional[str]):
    if not term:
        return list(items)
    needle = term.lower()
    return [item for item in items if needle in item.get("_search_blob", "")]


def _apply_multi_value(items: Iterable[Dict[str, Any]], field: str, values: Optional[List[str]]):
    if not values:
        return list(items)
    needles = {v.lower() for v in values}
    return [item for item in items if item.get(field, "").lower() in needles]


def _apply_tags(items: Iterable[Dict[str, Any]], tags: Optional[List[str]]):
    if not tags:
        return list(items)
    needles = {t.lower() for t in tags}
    return [item for item in items if needles.intersection(item.get("_tags", []))]


def _apply_age_range(items: Iterable[Dict[str, Any]], min_age: Optional[int], max_age: Optional[int]):
    _validate_range(min_age, max_age, "age range")
    result = list(items)
    if min_age is not None:
        result = [item for item in result if item.get("age", 0) >= min_age]
    if max_age is not None:
        result = [item for item in result if item.get("age", 0) <= max_age]
    return result


def _apply_date_range(items: Iterable[Dict[str, Any]], date_from: Optional[str], date_to: Optional[str]):
    start = _parse_date(date_from)
    end = _parse_date(date_to)
    if start and end and start > end:
        raise QueryValidationError("Invalid date range: start date exceeds end date.")

    result = list(items)
    if start:
        result = [item for item in result if item.get("_date") and item["_date"] >= start]
    if end:
        result = [item for item in result if item.get("_date") and item["_date"] <= end]
    return result


def _sort(items: Iterable[Dict[str, Any]], sort_by: str, sort_order: Optional[str]):
    sort_by = sort_by or "date"
    allowed_fields = {"date", "quantity", "customer_name"}
    if sort_by not in allowed_fields:
        raise QueryValidationError(f"sort_by must be one of {allowed_fields}.")

    default_orders = {"date": "desc", "quantity": "desc", "customer_name": "asc"}
    resolved_order = (sort_order or default_orders[sort_by]).lower()
    if resolved_order not in {"asc", "desc"}:
        raise QueryValidationError("sort_order must be 'asc' or 'desc'.")

    reverse = resolved_order == "desc"
    if sort_by == "date":
        key_fn = lambda x: x.get("_date")
    elif sort_by == "quantity":
        key_fn = lambda x: x.get("quantity", 0)
    else:
        key_fn = lambda x: x.get("customer_name", "").lower()

    return sorted(items, key=key_fn, reverse=reverse), resolved_order


def _paginate(items: List[Dict[str, Any]], page: int, page_size: int):
    total = len(items)
    total_pages = ceil(total / page_size) if page_size else 0
    start = (page - 1) * page_size
    end = start + page_size
    return items[start:end], total, total_pages


def query_transactions(
    dataset: List[Dict[str, Any]],
    *,
    search: Optional[str] = None,
    genders: Optional[List[str]] = None,
    regions: Optional[List[str]] = None,
    categories: Optional[List[str]] = None,
    payment_methods: Optional[List[str]] = None,
    tags: Optional[List[str]] = None,
    age_min: Optional[int] = None,
    age_max: Optional[int] = None,
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
    sort_by: str = "date",
    sort_order: Optional[str] = None,
    page: int = 1,
    page_size: int = 10,
):
    """
    Apply search, filters, sorting and pagination over the in-memory dataset.
    Returns the final slice and metadata describing the query that was applied.
    """
    _validate_range(page, None, "page")  # simple non-negative guard
    filtered = _apply_search(dataset, search)
    filtered = _apply_multi_value(filtered, "gender", genders)
    filtered = _apply_multi_value(filtered, "customer_region", regions)
    filtered = _apply_multi_value(filtered, "product_category", categories)
    filtered = _apply_multi_value(filtered, "payment_method", payment_methods)
    filtered = _apply_tags(filtered, tags)
    filtered = _apply_age_range(filtered, age_min, age_max)
    filtered = _apply_date_range(filtered, date_from, date_to)

    sorted_items, resolved_order = _sort(filtered, sort_by, sort_order)
    page_items, total, total_pages = _paginate(sorted_items, page, page_size)

    sanitized_items = [{k: v for k, v in item.items() if not k.startswith("_")} for item in page_items]

    return {
        "data": sanitized_items,
        "meta": {
            "page": page,
            "pageSize": page_size,
            "total": total,
            "totalPages": total_pages,
            "sortBy": sort_by,
            "sortOrder": resolved_order,
        },
    }

