# Shoply: a simple e-commerce store

Shoply is a small online store I built for **Task 1 of my CodeAlpha Full Stack Development internship**. You can browse products, look at a product's details, put things in a cart, register or log in, and place an order. The shop owner manages products and orders from Django's admin panel.

It's a learning project, so it's deliberately simple: no real payments, just cash on delivery.

## What it can do

- Product listing page with a search box
- Product details page with price, description and stock
- Shopping cart (add, change quantity, remove)
- Register, log in and log out
- Checkout with delivery details (login required)
- Order history for each user, showing only their own orders
- Stock goes down automatically when an order is placed
- Admin panel to add products and change an order's status (Pending, Paid, Shipped, Delivered, Cancelled)

## Built with

- **Frontend:** HTML, CSS, JavaScript (a little JS so "Add to cart" updates the cart count without reloading the page)
- **Backend:** Django (Python)
- **Database:** SQLite (tables for products, users, orders and order items)

## Run it on your computer

You need Python 3.10 or newer.

```
git clone https://github.com/<your-username>/CodeAlpha_SimpleEcommerceStore.git
cd CodeAlpha_SimpleEcommerceStore

python -m venv venv
venv\Scripts\activate          # Windows (on Mac/Linux: source venv/bin/activate)

pip install -r requirements.txt
python manage.py migrate
python manage.py seed_products     # adds 8 sample products
python manage.py createsuperuser   # your admin login
python manage.py runserver
```

Then open:

- Store: http://127.0.0.1:8000
- Admin panel: http://127.0.0.1:8000/admin/

If PowerShell refuses to run `activate`, run this first and try again:
`Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`

## How the project is organised

```
config/              settings and main URLs
store/
  models.py          Product, Order, OrderItem
  cart.py            the cart (kept in the user's session)
  views.py           product pages, cart, checkout, orders, registration
  forms.py           registration and checkout forms
  admin.py           admin panel setup
  templates/         HTML pages
  static/            style.css and app.js
  tests.py           automated tests
```

## How ordering works

The cart lives in the session, so you can add items before logging in. When you check out, the app checks stock again, saves the order and its items, reduces stock, and clears the cart. All of that happens inside one database transaction, so if something fails halfway, nothing is saved and stock isn't lost. Each order item stores the product name and price at the time of purchase, so old orders don't change if a product is edited later.

## Tests

```
python manage.py test store
```

The tests cover search, cart totals, stock limits, registration, checkout, and making sure one user can't open another user's order.

## What I learned

- How a Django project fits together: models (database tables), views (the logic), templates (the HTML) and URLs, and how one request travels through all four
- Keeping a shopping cart in the session, so visitors can shop before they log in
- Why checkout runs inside a database transaction: the order is saved and the stock goes down together, or neither happens
- Using Django's built-in login system and admin panel, and how much work they save
- Making sure users can only open their own orders
- Writing automated tests for the cart totals, stock limits, checkout and order privacy
- Using a little JavaScript (`fetch`) to update the cart count without reloading the page

## What I'd add next

- Product categories and filters
- Image uploads instead of image links
- Putting stock back when an order is cancelled
- A real payment option such as Razorpay

## About me

Akshat Jaiswal, BCA student from Prayagraj.

LinkedIn: https://www.linkedin.com/in/akshatjais22
