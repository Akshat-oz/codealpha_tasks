from decimal import Decimal

from .models import Product


class Cart:
    """The shopping cart.

    It is stored in the user's session as a dictionary like {"3": 2, "7": 1},
    meaning 2 pieces of product 3 and 1 piece of product 7.
    Because of this we don't need a database table for the cart.
    """

    def __init__(self, request):
        self.session = request.session
        # take the cart from the session, or start with an empty one
        if "cart" not in self.session:
            self.session["cart"] = {}
        self.cart = self.session["cart"]

    def add(self, product, quantity=1):
        """Add some pieces on top of what is already in the cart."""
        old_quantity = self.cart.get(str(product.id), 0)
        self.set_quantity(product, old_quantity + quantity)

    def set_quantity(self, product, quantity):
        """Set the exact quantity of a product."""
        # we cannot sell more than what is in stock
        if quantity > product.stock:
            quantity = product.stock

        if quantity <= 0:
            self.remove(product.id)
        else:
            self.cart[str(product.id)] = quantity
            self.session.modified = True  # tell Django the session changed

    def remove(self, product_id):
        if str(product_id) in self.cart:
            del self.cart[str(product_id)]
            self.session.modified = True

    def clear(self):
        self.session["cart"] = {}
        self.session.modified = True

    def get_items(self):
        """Return a list with the product, quantity and subtotal of each item."""
        items = []
        for product_id, quantity in list(self.cart.items()):
            try:
                product = Product.objects.get(id=int(product_id))
            except Product.DoesNotExist:
                # the product was deleted by the admin, so drop it from the cart
                self.remove(product_id)
                continue
            items.append({
                "product": product,
                "quantity": quantity,
                "subtotal": product.price * quantity,
            })
        return items

    def count(self):
        """Total number of pieces (this is the number shown in the navbar)."""
        return sum(self.cart.values())

    def get_total(self):
        total = Decimal("0")
        for item in self.get_items():
            total += item["subtotal"]
        return total
