class AppState:
    def __init__(self):
        self.current_user = None  # dict or None
        self.cart = []            # list of {product_id, name, qty, price, unit}

    @property
    def is_admin(self):
        return self.current_user and self.current_user.get("role") == "admin"

    @property
    def is_client(self):
        return self.current_user and self.current_user.get("role") == "client"

    def add_to_cart(self, product: dict, qty: int = 1):
        for item in self.cart:
            if item["product_id"] == product["id"]:
                item["qty"] += qty
                return
        self.cart.append({
            "product_id": product["id"],
            "name": product["name"],
            "qty": qty,
            "price": product["price"],
            "unit": product.get("unit", "шт"),
        })

    def remove_from_cart(self, product_id: str):
        self.cart = [i for i in self.cart if i["product_id"] != product_id]

    def clear_cart(self):
        self.cart = []

    def cart_total(self):
        return sum(i["qty"] * i["price"] for i in self.cart)

    def logout(self):
        self.current_user = None
        self.cart = []
