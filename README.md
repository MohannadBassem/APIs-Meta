# Little Lemon REST API (APIs-Meta)

A Django REST Framework API for the Little Lemon restaurant featuring token-based authentication (Djoser), menu browsing, shopping carts, atomic order creation, and role-based access control (`Manager`, `Delivery crew`, and customers).

## Features

- **Authentication:** Token and session auth via Djoser (`/auth/users/`, `/auth/token/login/`)
- **Menu & Categories:** Searchable, ordered, paginated endpoints with admin-only write access
- **Cart Management:** Per-user cart with automatic price calculation and validation
- **Orders:** Atomic order creation transferring all cart items in a single transaction
- **Role Management:** Manage `Manager` and `Delivery crew` groups via dedicated endpoints

## Quick Start

```bash
cd LittleLemon
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r ../requirements.txt
python manage.py migrate
python manage.py runserver
```

## API Endpoints

| Endpoint | Methods | Description |
| --- | --- | --- |
| `/api/categories` | `GET`, `POST` | List or create menu categories |
| `/api/menu-items` | `GET`, `POST` | List (searchable/orderable) or create menu items |
| `/api/menu-items/<id>` | `GET`, `PUT`, `PATCH`, `DELETE` | Retrieve or manage a single menu item |
| `/api/cart/menu-items` | `GET`, `POST`, `DELETE` | View, add to, or clear the user's cart |
| `/api/orders` | `GET`, `POST` | List role-scoped orders or create an order from cart |
| `/api/orders/<id>` | `GET`, `PATCH`, `DELETE` | Retrieve, update status/crew, or delete an order |
| `/api/groups/manager/users` | `GET`, `POST`, `DELETE` | Manage managers (admin only) |
| `/api/groups/delivery-crew/users` | `GET`, `POST`, `DELETE` | Manage delivery crew (manager/admin only) |

## Running Tests

```bash
cd LittleLemon
python manage.py test
```
