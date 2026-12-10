from decimal import Decimal

from django.core.management.base import BaseCommand
from django.utils.text import slugify

from store.models import Product

ITEMS = [
    ("Wireless Earbuds", "🎧", 1499, 25, "Bluetooth 5.3 earbuds with 24-hour battery life and a pocket-size charging case."),
    ("Mechanical Keyboard", "⌨️", 3299, 12, "Compact 75% layout, hot-swappable switches and per-key RGB backlight."),
    ("Running Shoes", "👟", 2599, 30, "Lightweight breathable mesh with a cushioned sole, built for daily runs."),
    ("Steel Water Bottle", "🧴", 599, 80, "1 litre double-wall insulated bottle. Keeps drinks cold for 24 hours."),
    ("Backpack 30L", "🎒", 1899, 18, "Water-resistant laptop backpack with padded straps and a USB charging port."),
    ("Desk Lamp", "💡", 899, 40, "Dimmable LED lamp with three colour temperatures and a flexible neck."),
    ("Python Crash Course", "📘", 749, 50, "Hands-on, project-based introduction to programming with Python."),
    ("Smart Watch", "⌚", 4999, 8, "AMOLED display, heart-rate and sleep tracking, 7-day battery."),
]


class Command(BaseCommand):
    help = "Insert sample products"

    def handle(self, *args, **opts):
        for name, emoji, price, stock, desc in ITEMS:
            Product.objects.update_or_create(
                slug=slugify(name),
                defaults=dict(name=name, emoji=emoji, price=Decimal(price), stock=stock, description=desc),
            )
        self.stdout.write(self.style.SUCCESS(f"{len(ITEMS)} products ready."))
