from fastapi import APIRouter, Request

router = APIRouter()

@router.get("/filters")
async def get_filters(request: Request):
    db = request.app.mongodb
    collection = db["transactions"]

    categories = await collection.distinct("Product Category")
    regions = await collection.distinct("Customer Region")
    tags = await collection.distinct("Tags")
    payment_methods = await collection.distinct("Payment Method")
    order_statuses = await collection.distinct("Order Status")
    delivery_types = await collection.distinct("Delivery Type")
    brands = await collection.distinct("Brand")
    genders = await collection.distinct("Gender")

    return {
        "categories": categories,
        "regions": regions,
        "tags": tags,
        "payment_methods": payment_methods,
        "order_statuses": order_statuses,
        "delivery_types": delivery_types,
        "brands": brands,
        "genders": genders
    }
