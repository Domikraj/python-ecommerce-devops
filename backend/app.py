import os
import re
from datetime import datetime, timezone

from flask import Flask, jsonify, request
from pymongo import MongoClient
from pymongo.errors import PyMongoError
from bson import ObjectId

app = Flask(__name__)
MONGO_URI = os.getenv(
    "MONGO_URI",
    "mongodb://admin:localdevpassword@localhost:27017/ecommerce?authSource=admin"
)
client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=3000)
db = client["ecommerce"]
products = db["products"]
orders = db["orders"]

SAMPLE_PRODUCTS = [
    {"name": "Wireless Headphones", "description": "Comfortable Bluetooth headphones", "price": 2499, "category": "Electronics", "emoji": "🎧"},
    {"name": "Smart Watch", "description": "Everyday fitness and notification watch", "price": 3999, "category": "Electronics", "emoji": "⌚"},
    {"name": "Travel Backpack", "description": "Durable bag for work and travel", "price": 1299, "category": "Accessories", "emoji": "🎒"},
    {"name": "Running Shoes", "description": "Lightweight everyday running shoes", "price": 2199, "category": "Fashion", "emoji": "👟"},
]


def serialize_product(product):
    return {
        "id": str(product["_id"]),
        "name": product["name"],
        "description": product.get("description", ""),
        "price": product["price"],
        "category": product.get("category", "General"),
        "emoji": product.get("emoji", "🛍️"),
    }


@app.get("/api/health")
def health():
    try:
        client.admin.command("ping")
        return jsonify({"status": "ok", "service": "python-ecommerce-api", "database": "connected"})
    except PyMongoError:
        return jsonify({"status": "degraded", "service": "python-ecommerce-api", "database": "disconnected"}), 503


@app.get("/api/products")
def get_products():
    try:
        if products.count_documents({}) == 0:
            products.insert_many(SAMPLE_PRODUCTS)
        result = [serialize_product(p) for p in products.find().sort("name", 1)]
        return jsonify(result)
    except PyMongoError:
        return jsonify({"error": "Database unavailable"}), 503


@app.post("/api/orders")
def create_order():
    data = request.get_json(silent=True) or {}
    customer = data.get("customer") or {}
    items = data.get("items")

    name = str(customer.get("name", "")).strip()
    email = str(customer.get("email", "")).strip()
    if not name or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        return jsonify({"error": "A customer name and valid email are required."}), 400
    if not isinstance(items, list) or not items:
        return jsonify({"error": "The cart must contain at least one item."}), 400

    order_items = []
    total = 0
    try:
        for item in items:
            try:
                product_id = ObjectId(str(item.get("product_id", "")))
                quantity = int(item.get("quantity", 0))
            except (ValueError, TypeError):
                return jsonify({"error": "Invalid product ID or quantity."}), 400
            if quantity < 1 or quantity > 99:
                return jsonify({"error": "Quantity must be between 1 and 99."}), 400
            product = products.find_one({"_id": product_id})
            if not product:
                return jsonify({"error": "A selected product does not exist."}), 400
            line_total = product["price"] * quantity
            total += line_total
            order_items.append({
                "product_id": product_id,
                "name": product["name"],
                "price": product["price"],
                "quantity": quantity,
                "line_total": line_total,
            })

        order = {
            "customer": {"name": name, "email": email},
            "items": order_items,
            "total": total,
            "currency": "INR",
            "status": "demo_order",
            "created_at": datetime.now(timezone.utc),
        }
        result = orders.insert_one(order)
        return jsonify({
            "message": "Demo order placed successfully",
            "order_id": str(result.inserted_id),
            "total": total,
            "currency": "INR",
        }), 201
    except PyMongoError:
        return jsonify({"error": "Unable to save order; database unavailable."}), 503


@app.errorhandler(404)
def not_found(_error):
    return jsonify({"error": "Not found"}), 404


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")))
