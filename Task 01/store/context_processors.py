from .cart import Cart


def cart(request):
    # makes {{ cart_count }} available in every template (used in the navbar)
    return {"cart_count": Cart(request).count()}
