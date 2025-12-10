from fastapi import APIRouter, Request, Query
from typing import Dict, Any

router = APIRouter()


# --------------------------
# 1️⃣ BASIC PAGINATION
# --------------------------
@router.get("/transactions")
async def get_transactions(
    request: Request,
    page: int = 1,
    limit: int = 50
):
    db = request.app.mongodb
    skip = (page - 1) * limit

    cursor = db["transactions"].find().skip(skip).limit(limit)
    data = await cursor.to_list(length=limit)

    for doc in data:
        doc["_id"] = str(doc["_id"])

    total = await db["transactions"].count_documents({})

    return {"page": page, "limit": limit, "total": total, "data": data}


# --------------------------
# 2️⃣ MULTI-SELECT FILTER
# --------------------------
@router.get("/transactions/filter")
async def filter_transactions(
    request: Request,
    categories: list[str] = Query(None),
    regions: list[str] = Query(None),
    tags: list[str] = Query(None),
    payment_methods: list[str] = Query(None),
    order_statuses: list[str] = Query(None),
    delivery_types: list[str] = Query(None),
    brands: list[str] = Query(None),
    genders: list[str] = Query(None),
    page: int = 1,
    limit: int = 50
):
    db = request.app.mongodb
    query = {}

    if categories:
        query["Product Category"] = {"$in": categories}
    if regions:
        query["Customer Region"] = {"$in": regions}
    if tags:
        query["Tags"] = {"$in": tags}
    if payment_methods:
        query["Payment Method"] = {"$in": payment_methods}
    if order_statuses:
        query["Order Status"] = {"$in": order_statuses}
    if delivery_types:
        query["Delivery Type"] = {"$in": delivery_types}
    if brands:
        query["Brand"] = {"$in": brands}
    if genders:
        query["Gender"] = {"$in": genders}

    skip = (page - 1) * limit

    cursor = db["transactions"].find(query).skip(skip).limit(limit)
    data = await cursor.to_list(length=limit)

    for doc in data:
        doc["_id"] = str(doc["_id"])

    total = await db["transactions"].count_documents(query)

    return {
        "page": page,
        "limit": limit,
        "total": total,
        "filters_used": query,
        "data": data
    }


# --------------------------
# 3️⃣ SEARCH
# --------------------------
@router.get("/transactions/search")
async def search_transactions(
    request: Request,
    q: str,
    page: int = 1,
    limit: int = 50
):
    db = request.app.mongodb

    skip = (page - 1) * limit

    search_query = {
        "$or": [
            {"Customer Name": {"$regex": q, "$options": "i"}},
            {"Product Name": {"$regex": q, "$options": "i"}},
            {"Brand": {"$regex": q, "$options": "i"}},
            {"Store Location": {"$regex": q, "$options": "i"}},
            {"Employee Name": {"$regex": q, "$options": "i"}},
            {"Customer ID": {"$regex": q, "$options": "i"}},
            {"Product ID": {"$regex": q, "$options": "i"}}
        ]
    }

    cursor = db["transactions"].find(search_query).skip(skip).limit(limit)
    data = await cursor.to_list(length=limit)

    for doc in data:
        doc["_id"] = str(doc["_id"])

    total = await db["transactions"].count_documents(search_query)

    return {"query": q, "page": page, "limit": limit, "total": total, "data": data}


# --------------------------
# 4️⃣ SORTING
# --------------------------
@router.get("/transactions/sort")
async def sort_transactions(
    request: Request,
    sort_by: str = "final_amount",
    order: str = "desc",
    page: int = 1,
    limit: int = 50
):
    db = request.app.mongodb
    skip = (page - 1) * limit

    sort_fields = {
        "final_amount": "Final Amount",
        "total_amount": "Total Amount",
        "price": "Price per Unit",
        "discount": "Discount Percentage",
        "quantity": "Quantity",
        "date": "Date"
    }

    if sort_by not in sort_fields:
        return {"error": "Invalid sort_by field"}

    field = sort_fields[sort_by]
    sort_order = 1 if order == "asc" else -1

    cursor = (
        db["transactions"]
        .find()
        .sort(field, sort_order)
        .skip(skip)
        .limit(limit)
    )

    data = await cursor.to_list(length=limit)

    for doc in data:
        doc["_id"] = str(doc["_id"])

    total = await db["transactions"].count_documents({})

    return {
        "sort_by": sort_by,
        "order": order,
        "page": page,
        "limit": limit,
        "total": total,
        "data": data
    }


# --------------------------
# 5️⃣ COMBINED QUERY (FILTER + SEARCH + SORT + PAGINATION)
# --------------------------
@router.get("/transactions/query")
async def query_transactions(
    request: Request,
    categories: list[str] = Query(None),
    regions: list[str] = Query(None),
    tags: list[str] = Query(None),
    payment_methods: list[str] = Query(None),
    order_statuses: list[str] = Query(None),
    delivery_types: list[str] = Query(None),
    brands: list[str] = Query(None),
    genders: list[str] = Query(None),
    q: str = None,
    sort_by: str = "final_amount",
    order: str = "desc",
    page: int = 1,
    limit: int = 50
):
    db = request.app.mongodb
    query = {}

    if categories:
        query["Product Category"] = {"$in": categories}
    if regions:
        query["Customer Region"] = {"$in": regions}
    if tags:
        query["Tags"] = {"$in": tags}
    if payment_methods:
        query["Payment Method"] = {"$in": payment_methods}
    if order_statuses:
        query["Order Status"] = {"$in": order_statuses}
    if delivery_types:
        query["Delivery Type"] = {"$in": delivery_types}
    if brands:
        query["Brand"] = {"$in": brands}
    if genders:
        query["Gender"] = {"$in": genders}

    if q:
        query["$or"] = [
            {"Customer Name": {"$regex": q, "$options": "i"}},
            {"Product Name": {"$regex": q, "$options": "i"}},
            {"Brand": {"$regex": q, "$options": "i"}},
            {"Store Location": {"$regex": q, "$options": "i"}},
            {"Employee Name": {"$regex": q, "$options": "i"}},
            {"Customer ID": {"$regex": q, "$options": "i"}},
            {"Product ID": {"$regex": q, "$options": "i"}},
        ]

    sort_fields = {
        "final_amount": "Final Amount",
        "total_amount": "Total Amount",
        "price": "Price per Unit",
        "discount": "Discount Percentage",
        "quantity": "Quantity",
        "date": "Date"
    }

    if sort_by not in sort_fields:
        return {"error": "Invalid sort_by field"}

    field = sort_fields[sort_by]
    sort_order = 1 if order == "asc" else -1

    skip = (page - 1) * limit

    cursor = (
        db["transactions"]
        .find(query)
        .sort(field, sort_order)
        .skip(skip)
        .limit(limit)
    )

    data = await cursor.to_list(length=limit)

    for doc in data:
        doc["_id"] = str(doc["_id"])

    total = await db["transactions"].count_documents(query)

    return {
        "page": page,
        "limit": limit,
        "total": total,
        "filters_used": query,
        "sort_by": sort_by,
        "order": order,
        "query": q,
        "data": data
    }


# --------------------------
# 6️⃣ FILTER OPTIONS ENDPOINT  (FIXED — SINGLE ROUTER)
# --------------------------
@router.get("/filters")
async def get_filters(request: Request) -> Dict[str, Any]:
    db = request.app.mongodb
    coll = db["transactions"]

    distinct_fields = {
        "categories": "Product Category",
        "regions": "Customer Region",
        "brands": "Brand",
        "payment_methods": "Payment Method",
        "order_statuses": "Order Status",
        "delivery_types": "Delivery Type",
        "genders": "Gender",
        "customer_types": "Customer Type",
        "store_locations": "Store Location"
    }

    result = {}

    for key, field_name in distinct_fields.items():
        try:
            vals = await coll.distinct(field_name)
        except:
            vals = []
        clean = [v for v in vals if v]
        result[key] = sorted(clean, key=str.lower)

    # TAGS FIXED
    try:
        pipeline = [
            {"$project": {"tagsArr": {"$split": ["$Tags", ","]}}},
            {"$unwind": "$tagsArr"},
            {"$project": {"tag": {"$trim": {"input": "$tagsArr"}}}},
            {"$match": {"tag": {"$ne": ""}}},
            {"$group": {"_id": None, "tags": {"$addToSet": "$tag"}}}
        ]
        agg = await coll.aggregate(pipeline).to_list(length=1)
        tags = agg[0]["tags"] if agg else []
    except:
        tags = []

    result["tags"] = sorted(tags, key=str.lower)

    return result



@router.get("/summary/basic")
async def basic_summary(request: Request):
    db = request.app.mongodb
    coll = db["transactions"]

    # Total transactions
    total_transactions = await coll.count_documents({})

    # Total revenue (sum of Final Amount)
    revenue_pipeline = [
        {"$group": {"_id": None, "total": {"$sum": "$Final Amount"}}}
    ]
    revenue_result = await coll.aggregate(revenue_pipeline).to_list(1)
    total_revenue = revenue_result[0]["total"] if revenue_result else 0

    # Total unique customers
    customers = await coll.distinct("Customer ID")
    total_customers = len(customers)

    # Order status summary
    status_pipeline = [
        {"$group": {"_id": "$Order Status", "count": {"$sum": 1}}},
        {"$project": {"_id": 0, "status": "$_id", "count": 1}}
    ]
    order_status = await coll.aggregate(status_pipeline).to_list(None)

    # Category summary
    category_pipeline = [
        {"$group": {"_id": "$Product Category", "count": {"$sum": 1}}},
        {"$project": {"_id": 0, "category": "$_id", "count": 1}}
    ]
    category_stats = await coll.aggregate(category_pipeline).to_list(None)

    return {
        "total_transactions": total_transactions,
        "total_revenue": total_revenue,
        "total_customers": total_customers,
        "orders_by_status": order_status,
        "orders_by_category": category_stats
    }



@router.get("/summary/monthly-sales")
async def monthly_sales(request: Request):
    db = request.app.mongodb
    coll = db["transactions"]

    pipeline = [
        {
            "$project": {
                "month": {"$substr": ["$Date", 0, 7]},  # Extract YYYY-MM
                "Final Amount": 1
            }
        },
        {"$group": {"_id": "$month", "total": {"$sum": "$Final Amount"}}},
        {"$sort": {"_id": 1}}
    ]

    result = await coll.aggregate(pipeline).to_list(None)

    return {"monthly_sales": result}



@router.get("/summary/category-sales")
async def category_sales(request: Request):
    db = request.app.mongodb
    coll = db["transactions"]

    pipeline = [
        {"$group": {"_id": "$Product Category", "total": {"$sum": "$Final Amount"}}},
        {"$project": {"_id": 0, "category": "$_id", "total": 1}},
        {"$sort": {"total": -1}}
    ]

    result = await coll.aggregate(pipeline).to_list(None)

    return {"category_sales": result}



@router.get("/summary/payment-methods")
async def payment_methods(request: Request):
    db = request.app.mongodb
    coll = db["transactions"]

    pipeline = [
        {"$group": {"_id": "$Payment Method", "count": {"$sum": 1}}},
        {"$project": {"_id": 0, "method": "$_id", "count": 1}},
        {"$sort": {"count": -1}}
    ]

    result = await coll.aggregate(pipeline).to_list(None)

    return {"payment_method_distribution": result}


@router.get("/transactions/stats")
async def get_stats(request: Request):
    db = request.app.mongodb
    coll = db["transactions"]

    total_units = await coll.aggregate([
        {"$group": {"_id": None, "sum": {"$sum": "$Quantity"}}}
    ]).to_list(1)

    total_amount = await coll.aggregate([
        {"$group": {"_id": None, "sum": {"$sum": "$Final Amount"}}}
    ]).to_list(1)

    total_discount = await coll.aggregate([
        {"$group": {"_id": None, "sum": {"$sum": "$Discount Percentage"}}}
    ]).to_list(1)

    return {
        "total_units": total_units[0]["sum"] if total_units else 0,
        "total_amount": total_amount[0]["sum"] if total_amount else 0,
        "total_discount": total_discount[0]["sum"] if total_discount else 0,
    }
