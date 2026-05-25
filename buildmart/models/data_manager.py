import json
import os
import re
import uuid
from datetime import datetime

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
os.makedirs(DATA_DIR, exist_ok=True)

USERS_FILE = os.path.join(DATA_DIR, "users.json")
PRODUCTS_FILE = os.path.join(DATA_DIR, "products.json")
ORDERS_FILE = os.path.join(DATA_DIR, "orders.json")
SALES_FILE = os.path.join(DATA_DIR, "sales.json")
RETURNS_FILE = os.path.join(DATA_DIR, "returns.json")


def _load(path, default):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return default


def _save(path, data):
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        return True
    except Exception as e:
        print(f"Save error: {e}")
        return False


# ─── Validation ──────────────────────────────────────────────────────────────

def validate_email(email: str) -> bool:
    return bool(re.match(r"^[\w.+-]+@[\w-]+\.[a-zA-Z]{2,}$", email))


def validate_phone(phone: str) -> bool:
    return bool(re.match(r"^\+?[\d\s\-()]{7,15}$", phone))


def validate_price(price) -> bool:
    try:
        return float(price) >= 0
    except (TypeError, ValueError):
        return False


def get_users():
    users = _load(USERS_FILE, [])
    if not users:
        # Seed admin
        users = [{
            "id": "admin-001",
            "name": "Адміністратор",
            "email": "admin@buildmart.ua",
            "password": "admin123",
            "role": "admin",
            "phone": "+380000000000",
            "created_at": datetime.now().isoformat()
        }]
        _save(USERS_FILE, users)
    return users


def find_user(email: str, password: str):
    for u in get_users():
        if u["email"] == email and u["password"] == password:
            return u
    return None


def register_user(name: str, email: str, password: str, phone: str):
    if not validate_email(email):
        return None, "Невірний формат email"
    if not validate_phone(phone):
        return None, "Невірний формат телефону"
    if len(password) < 6:
        return None, "Пароль має бути мінімум 6 символів"
    if len(name.strip()) < 2:
        return None, "Введіть коректне ім'я"

    users = get_users()
    if any(u["email"] == email for u in users):
        return None, "Користувач з таким email вже існує"

    user = {
        "id": str(uuid.uuid4()),
        "name": name.strip(),
        "email": email.strip(),
        "password": password,
        "role": "client",
        "phone": phone.strip(),
        "created_at": datetime.now().isoformat()
    }
    users.append(user)
    _save(USERS_FILE, users)
    return user, None


def get_all_clients():
    return [u for u in get_users() if u["role"] == "client"]


def delete_user(user_id: str):
    users = [u for u in get_users() if u["id"] != user_id]
    return _save(USERS_FILE, users)


CATEGORIES = [
    "Цемент та суміші", "Цегла та блоки", "Лісоматеріали", "Покрівля",
    "Утеплення", "Оздоблення", "Труби та фітинги", "Електрика",
    "Кріплення", "Інструменти"
]


def get_products():
    products = _load(PRODUCTS_FILE, [])
    if not products:
        products = _seed_products()
        _save(PRODUCTS_FILE, products)
    return products


def _seed_products():
    return [
        {"id": str(uuid.uuid4()), "name": "Цемент М400 25кг", "category": "Цемент та суміші",
         "price": 185.00, "stock": 500, "unit": "мішок",
         "description": "Портландцемент марки М400, 25 кг", "image": "🧱"},
        {"id": str(uuid.uuid4()), "name": "Цегла червона", "category": "Цегла та блоки",
         "price": 8.50, "stock": 10000, "unit": "шт",
         "description": "Рядова керамічна цегла 250×120×65 мм", "image": "🪨"},
        {"id": str(uuid.uuid4()), "name": "Дошка обрізна 50×150×6м", "category": "Лісоматеріали",
         "price": 420.00, "stock": 200, "unit": "шт",
         "description": "Хвойна обрізна дошка, камерна сушка", "image": "🪵"},
        {"id": str(uuid.uuid4()), "name": "Мінвата 100мм рулон", "category": "Утеплення",
         "price": 850.00, "stock": 150, "unit": "рулон",
         "description": "Мінеральна вата для утеплення стін та покрівлі", "image": "🌡️"},
        {"id": str(uuid.uuid4()), "name": "Черепиця металева", "category": "Покрівля",
         "price": 280.00, "stock": 800, "unit": "м²",
         "description": "Металочерепиця з полімерним покриттям", "image": "🏠"},
        {"id": str(uuid.uuid4()), "name": "Гіпсокартон 12.5мм", "category": "Оздоблення",
         "price": 320.00, "stock": 400, "unit": "лист",
         "description": "Стандартний гіпсокартон 1200×2500×12.5мм", "image": "📋"},
        {"id": str(uuid.uuid4()), "name": "Труба ПВХ 110мм", "category": "Труби та фітинги",
         "price": 145.00, "stock": 300, "unit": "п.м.",
         "description": "Каналізаційна труба ПВХ діаметр 110 мм", "image": "🔧"},
        {"id": str(uuid.uuid4()), "name": "Кабель ВВГнг 3×2.5", "category": "Електрика",
         "price": 85.00, "stock": 1000, "unit": "п.м.",
         "description": "Силовий кабель негорючий", "image": "⚡"},
        {"id": str(uuid.uuid4()), "name": "Анкер-болт М10×150", "category": "Кріплення",
         "price": 12.00, "stock": 5000, "unit": "шт",
         "description": "Анкер-болт хімічний, оцинкований", "image": "🔩"},
        {"id": str(uuid.uuid4()), "name": "Перфоратор Bosch GBH 2-26", "category": "Інструменти",
         "price": 4500.00, "stock": 25, "unit": "шт",
         "description": "Електричний перфоратор 800 Вт", "image": "🛠️"},
    ]


def add_product(name, category, price, stock, unit, description, image_path=""):
    if not name.strip():
        return None, "Назва товару обов'язкова"
    if category not in CATEGORIES:
        return None, "Оберіть категорію"
    if not validate_price(price):
        return None, "Невірна ціна"
    try:
        stock_int = int(stock)
        if stock_int < 0:
            raise ValueError
    except (TypeError, ValueError):
        return None, "Невірна кількість на складі"

    products = get_products()
    product = {
        "id": str(uuid.uuid4()),
        "name": name.strip(),
        "category": category,
        "price": float(price),
        "stock": stock_int,
        "unit": unit.strip() or "шт",
        "description": description.strip(),
        "image": "📦",
        "image_path": image_path.strip() if image_path else "",
        "created_at": datetime.now().isoformat()
    }
    products.append(product)
    _save(PRODUCTS_FILE, products)
    return product, None


def update_product(product_id, **kwargs):
    products = get_products()
    for p in products:
        if p["id"] == product_id:
            if "price" in kwargs and not validate_price(kwargs["price"]):
                return False, "Невірна ціна"
            for k, v in kwargs.items():
                if k == "price":
                    p[k] = float(v)
                elif k == "stock":
                    p[k] = int(v)
                else:
                    p[k] = v
            _save(PRODUCTS_FILE, products)
            return True, None
    return False, "Товар не знайдено"


def delete_product(product_id: str):
    products = [p for p in get_products() if p["id"] != product_id]
    return _save(PRODUCTS_FILE, products)


def search_products(query="", category="", min_price=None, max_price=None, in_stock_only=False):
    products = get_products()
    result = []
    for p in products:
        if query and query.lower() not in p["name"].lower() and query.lower() not in p["description"].lower():
            continue
        if category and p["category"] != category:
            continue
        if min_price is not None and p["price"] < min_price:
            continue
        if max_price is not None and p["price"] > max_price:
            continue
        if in_stock_only and p["stock"] <= 0:
            continue
        result.append(p)
    return result


def get_orders():
    return _load(ORDERS_FILE, [])


def create_order(user_id: str, user_name: str, items: list):
    """items: list of {product_id, name, qty, price}"""
    products = get_products()
    prod_map = {p["id"]: p for p in products}

    for item in items:
        p = prod_map.get(item["product_id"])
        if not p:
            return None, f"Товар не знайдено: {item['name']}"
        if p["stock"] < item["qty"]:
            return None, f"Недостатньо на складі: {p['name']} (є {p['stock']})"

    # Deduct stock
    for item in items:
        prod_map[item["product_id"]]["stock"] -= item["qty"]
    _save(PRODUCTS_FILE, products)

    total = sum(i["qty"] * i["price"] for i in items)
    order = {
        "id": str(uuid.uuid4()),
        "user_id": user_id,
        "user_name": user_name,
        "items": items,
        "total": total,
        "status": "Новий",
        "created_at": datetime.now().isoformat()
    }
    orders = get_orders()
    orders.append(order)
    _save(ORDERS_FILE, orders)

    # Record sale
    sales = _load(SALES_FILE, [])
    sales.append({
        "order_id": order["id"],
        "user_id": user_id,
        "total": total,
        "date": datetime.now().isoformat()
    })
    _save(SALES_FILE, sales)
    return order, None


def get_user_orders(user_id: str):
    return [o for o in get_orders() if o["user_id"] == user_id]


def update_order_status(order_id: str, status: str):
    orders = get_orders()
    for o in orders:
        if o["id"] == order_id:
            o["status"] = status
            return _save(ORDERS_FILE, orders)
    return False


def process_return(order_id: str, reason: str):
    orders = get_orders()
    order = next((o for o in orders if o["id"] == order_id), None)
    if not order:
        return False, "Замовлення не знайдено"

    # Restore stock
    products = get_products()
    prod_map = {p["id"]: p for p in products}
    for item in order["items"]:
        if item["product_id"] in prod_map:
            prod_map[item["product_id"]]["stock"] += item["qty"]
    _save(PRODUCTS_FILE, products)

    order["status"] = "Повернено"
    _save(ORDERS_FILE, orders)

    returns = _load(RETURNS_FILE, [])
    returns.append({
        "id": str(uuid.uuid4()),
        "order_id": order_id,
        "reason": reason,
        "date": datetime.now().isoformat()
    })
    _save(RETURNS_FILE, returns)
    return True, None


def get_report():
    orders = get_orders()
    sales = _load(SALES_FILE, [])
    returns = _load(RETURNS_FILE, [])
    products = get_products()

    total_revenue = sum(s["total"] for s in sales)
    total_orders = len(orders)
    total_returns = len(returns)
    low_stock = [p for p in products if p["stock"] < 10]
    top_products = {}
    for o in orders:
        for item in o.get("items", []):
            pid = item["product_id"]
            top_products[pid] = top_products.get(pid, {"name": item["name"], "qty": 0})
            top_products[pid]["qty"] += item["qty"]

    top_sorted = sorted(top_products.values(), key=lambda x: x["qty"], reverse=True)[:5]

    return {
        "total_revenue": total_revenue,
        "total_orders": total_orders,
        "total_returns": total_returns,
        "low_stock": low_stock,
        "top_products": top_sorted,
        "total_clients": len(get_all_clients()),
    }
