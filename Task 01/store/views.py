from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .cart import Cart
from .forms import CheckoutForm, RegisterForm
from .models import Order, OrderItem, Product


class NotEnoughStock(Exception):
    """Raised during checkout when a product has run out."""


# ---------- Products ----------

def product_list(request):
    """Home page: all products, with an optional search."""
    search = request.GET.get("q", "").strip()
    products = Product.objects.all()
    if search:
        # look in both the name and the description
        products = products.filter(Q(name__icontains=search) | Q(description__icontains=search))
    return render(request, "store/product_list.html", {"products": products, "q": search})


def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug)
    return render(request, "store/product_detail.html", {"product": product})


# ---------- Cart ----------

def cart_detail(request):
    cart = Cart(request)
    return render(request, "store/cart.html", {
        "items": cart.get_items(),
        "total": cart.get_total(),
    })


@require_POST
def cart_add(request, product_id):
    product = get_object_or_404(Product, pk=product_id)
    cart = Cart(request)

    # read the quantity from the form (default 1)
    try:
        quantity = int(request.POST.get("quantity", 1))
    except ValueError:
        quantity = 1
    if quantity < 1:
        quantity = 1

    if product.stock == 0:
        added = False
        message = product.name + " is out of stock."
    else:
        cart.add(product, quantity)
        added = True
        message = "Added " + product.name + " to your cart."

    # JavaScript sends this header, so we reply with JSON and the page doesn't reload
    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return JsonResponse({"ok": added, "message": message, "count": cart.count()})

    # normal form submit (JavaScript off)
    if added:
        messages.success(request, message)
        return redirect("cart_detail")
    messages.error(request, message)
    return redirect(product)  # goes to product.get_absolute_url()


@require_POST
def cart_update(request, product_id):
    product = get_object_or_404(Product, pk=product_id)
    try:
        quantity = int(request.POST.get("quantity", 1))
    except ValueError:
        quantity = 1
    Cart(request).set_quantity(product, quantity)
    return redirect("cart_detail")


@require_POST
def cart_remove(request, product_id):
    Cart(request).remove(product_id)
    return redirect("cart_detail")


# ---------- Checkout and orders ----------

@login_required
def checkout(request):
    cart = Cart(request)
    items = cart.get_items()

    if not items:
        messages.info(request, "Your cart is empty.")
        return redirect("product_list")

    form = CheckoutForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        try:
            # atomic = either everything inside is saved, or nothing is.
            # So if the last item fails, the order and stock changes are undone.
            with transaction.atomic():
                order = form.save(commit=False)
                order.user = request.user
                order.save()

                total = 0
                for item in items:
                    # lock this product row and read the latest stock,
                    # in case someone else bought it a moment ago
                    product = Product.objects.select_for_update().get(pk=item["product"].pk)

                    if product.stock < item["quantity"]:
                        raise NotEnoughStock("Only " + str(product.stock) + " left of " + product.name + ".")

                    product.stock = product.stock - item["quantity"]
                    product.save()

                    OrderItem.objects.create(
                        order=order,
                        product=product,
                        name=product.name,
                        price=product.price,
                        quantity=item["quantity"],
                    )
                    total = total + product.price * item["quantity"]

                order.total = total
                order.save()
        except NotEnoughStock as error:
            messages.error(request, str(error))
            return redirect("cart_detail")

        cart.clear()
        messages.success(request, "Order #" + str(order.pk) + " placed. Thank you!")
        return redirect("order_detail", pk=order.pk)

    return render(request, "store/checkout.html", {
        "form": form,
        "items": items,
        "total": cart.get_total(),
    })


@login_required
def order_list(request):
    orders = Order.objects.filter(user=request.user)
    return render(request, "store/order_list.html", {"orders": orders})


@login_required
def order_detail(request, pk):
    # filtering by user means nobody can open another person's order (they get a 404)
    order = get_object_or_404(Order, pk=pk, user=request.user)
    return render(request, "store/order_detail.html", {"order": order})


# ---------- Registration ----------

def register(request):
    if request.user.is_authenticated:
        return redirect("product_list")

    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)  # log the new user in straight away
        messages.success(request, "Welcome! Your account has been created.")
        return redirect("product_list")
    return render(request, "registration/register.html", {"form": form})
