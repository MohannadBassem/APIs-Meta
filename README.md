<div align="center">
  <h1>🍋 Little Lemon REST API</h1>
  <p>A role-based Django REST Framework backend for restaurant menu management, shopping carts, atomic order creation, and delivery crew workflows.</p>

  <p>
    <img src="https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python" />
    <img src="https://img.shields.io/badge/Django-5.x-092E20?style=for-the-badge&logo=django&logoColor=white" alt="Django" />
    <img src="https://img.shields.io/badge/DRF-REST_API-A30000?style=for-the-badge&logo=django&logoColor=white" alt="DRF" />
    <img src="https://img.shields.io/badge/Auth-Djoser_Token-4B5563?style=for-the-badge" alt="Djoser" />
  </p>
</div>

---

## ✨ Features

- **Token & Session Authentication** — Powered by Djoser (`/auth/users/`, `/auth/token/login/`)
- **Role-Based Access Control** — Separate permissions for **Admins**, **Managers**, **Delivery crew**, and **Customers**
- **Menu & Categories** — Public read access with search (`?search=`), ordering (`?ordering=price`), pagination, and admin-only writes
- **Per-User Cart** — Automatic `unit_price` lookup, total calculation, and positive quantity validation
- **Atomic Orders** — Converts all cart items into an `Order` + `OrderItem` records inside a single `transaction.atomic()` block
- **Rate Limiting** — Built-in throttling (`30/min` anonymous, `60/min` authenticated)

---

## 📡 API Endpoints

| Endpoint | Methods | Access | Description |
| --- | --- | --- | --- |
| `/auth/users/` | `POST` | Public | Register a new user account |
| `/auth/token/login/` | `POST` | Public | Obtain an auth token |
| `/api/categories` | `GET`, `POST` | Public / Admin | List or create menu categories |
| `/api/menu-items` | `GET`, `POST` | Public / Admin | List (search/order/paginate) or create menu items |
| `/api/menu-items/<id>` | `GET`, `PUT`, `PATCH`, `DELETE` | Public / Admin | Retrieve or manage a single menu item |
| `/api/cart/menu-items` | `GET`, `POST`, `DELETE` | Authenticated | View, add to, or clear the user's cart |
| `/api/orders` | `GET`, `POST` | Authenticated | List role-scoped orders or create an order from cart |
| `/api/orders/<id>` | `GET`, `PATCH`, `DELETE` | Role-scoped | View, update status/crew, or delete an order |
| `/api/groups/manager/users` | `GET`, `POST`, `DELETE` | Admin | Manage `Manager` group membership |
| `/api/groups/delivery-crew/users` | `GET`, `POST`, `DELETE` | Manager / Admin | Manage `Delivery crew` group membership |

---

## 🚀 Quick Start

```bash
git clone https://github.com/MohannadBassem/APIs-Meta.git
cd APIs-Meta/LittleLemon

python -m venv .venv
source .venv/bin/activate      # On Windows: .venv\Scripts\activate

pip install -r ../requirements.txt
python manage.py migrate
python manage.py runserver
```

---

## 🧪 Running Tests

```bash
cd LittleLemon
python manage.py test
```

Covers public menu browsing, customer write-protection (`403`), and the full cart-to-order creation flow.
