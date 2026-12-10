from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Order, Product


class ShopTests(TestCase):
    def setUp(self):
        # two products to test with
        self.pen = Product.objects.create(name="Pen", slug="pen", description="Blue pen", price=Decimal("10"), stock=5)
        self.book = Product.objects.create(name="Book", slug="book", description="Notebook", price=Decimal("250"), stock=1)
        self.address = {"full_name": "Asha", "phone": "9999999999", "address": "1 Road", "city": "Prayagraj", "pincode": "211001"}

    def test_list_search_and_detail(self):
        page = self.client.get(reverse("product_list"))
        self.assertContains(page, "Pen")
        page = self.client.get(reverse("product_list"), {"q": "zzz"})
        self.assertNotContains(page, "Pen")
        page = self.client.get(self.pen.get_absolute_url())
        self.assertContains(page, "Add to cart")

    def test_cart_total_and_stock_limit(self):
        self.client.post(reverse("cart_add", args=[self.pen.id]), {"quantity": 3})
        self.client.post(reverse("cart_add", args=[self.book.id]), {"quantity": 9})  # only 1 in stock
        page = self.client.get(reverse("cart_detail"))
        self.assertEqual(page.context["total"], Decimal("280"))  # 3*10 + 1*250

        self.client.post(reverse("cart_remove", args=[self.book.id]))
        page = self.client.get(reverse("cart_detail"))
        self.assertEqual(page.context["total"], Decimal("30"))

    def test_add_to_cart_with_javascript_request(self):
        response = self.client.post(
            reverse("cart_add", args=[self.pen.id]),
            {"quantity": 2},
            headers={"X-Requested-With": "XMLHttpRequest"},
        )
        self.assertEqual(response.json()["count"], 2)

    def test_checkout_needs_login(self):
        self.client.post(reverse("cart_add", args=[self.pen.id]))
        response = self.client.get(reverse("checkout"))
        self.assertEqual(response.status_code, 302)  # redirected to login

    def test_register_and_place_order(self):
        self.client.post(reverse("register"), {
            "username": "asha", "email": "asha@example.com",
            "password1": "Str0ng!pass99", "password2": "Str0ng!pass99",
        })
        self.client.post(reverse("cart_add", args=[self.pen.id]), {"quantity": 2})
        response = self.client.post(reverse("checkout"), self.address)

        order = Order.objects.get()
        self.assertRedirects(response, reverse("order_detail", args=[order.pk]))
        self.assertEqual(order.total, Decimal("20"))

        self.pen.refresh_from_db()
        self.assertEqual(self.pen.stock, 3)  # 5 - 2

        page = self.client.get(reverse("cart_detail"))
        self.assertEqual(len(page.context["items"]), 0)  # cart was emptied

    def test_user_cannot_see_other_users_order(self):
        user1 = User.objects.create_user("user1", password="x")
        user2 = User.objects.create_user("user2", password="x")
        order = Order.objects.create(user=user1, **self.address)
        self.client.force_login(user2)
        response = self.client.get(reverse("order_detail", args=[order.pk]))
        self.assertEqual(response.status_code, 404)

    def test_checkout_fails_if_stock_ran_out(self):
        user = User.objects.create_user("buyer", password="x")
        self.client.force_login(user)
        self.client.post(reverse("cart_add", args=[self.book.id]))
        Product.objects.filter(pk=self.book.pk).update(stock=0)  # someone else bought it
        self.client.post(reverse("checkout"), self.address)
        self.assertEqual(Order.objects.count(), 0)
