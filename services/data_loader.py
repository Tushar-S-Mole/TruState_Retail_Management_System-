import csv
from datetime import datetime
from typing import List

from models.transaction import Transaction


def _to_int(value: str) -> int:
    """Safe integer conversion to tolerate empty/invalid values."""
    try:
        return int(value)
    except Exception:
        return 0


def _parse_date(value: str):
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except Exception:
        return None


def _parse_tags(value: str) -> List[str]:
    if not value:
        return []
    return [tag.strip().lower() for tag in value.split(",") if tag.strip()]


def load_transactions():
    """
    Load the CSV once at startup and enrich each record with helper fields
    (parsed date, normalized tags) to keep runtime filtering fast.
    """
    data = []
    with open("data/transactions.csv", "r", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            try:
                record = Transaction(
                    transaction_id=row["Transaction ID"],
                    date=row["Date"],
                    customer_id=row["Customer ID"],
                    customer_name=row["Customer Name"],
                    phone_number=row["Phone Number"],
                    gender=row["Gender"],
                    age=_to_int(row["Age"]),
                    customer_region=row["Customer Region"],
                    customer_type=row["Customer Type"],
                    product_id=row["Product ID"],
                    product_name=row["Product Name"],
                    brand=row["Brand"],
                    product_category=row["Product Category"],
                    tags=row["Tags"],
                    quantity=_to_int(row["Quantity"]),
                    price_per_unit=_to_int(row["Price per Unit"]),
                    discount_percentage=_to_int(row["Discount Percentage"]),
                    total_amount=_to_int(row["Total Amount"]),
                    final_amount=_to_int(row["Final Amount"]),
                    payment_method=row["Payment Method"],
                    order_status=row["Order Status"],
                    delivery_type=row["Delivery Type"],
                    store_id=row["Store ID"],
                    store_location=row["Store Location"],
                    salesperson_id=row["Salesperson ID"],
                    employee_name=row["Employee Name"],
                ).dict()

                # Enriched fields used internally; stripped before returning to clients.
                record["_date"] = _parse_date(record["date"])
                record["_tags"] = _parse_tags(record["tags"])
                record["_search_blob"] = f"{record['customer_name']} {record['phone_number']}".lower()

                data.append(record)
            except Exception:
                # Skip malformed rows instead of crashing the API.
                continue

    return data
