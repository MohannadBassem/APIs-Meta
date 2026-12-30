from django.contrib.auth.models import Group, User
from rest_framework.test import APITestCase

from .models import Category, MenuItem, Order


class LittleLemonAPITests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='customer', password='password123')
        self.admin = User.objects.create_superuser(
            username='admin', email='admin@example.com', password='password123'
        )
        self.category = Category.objects.create(slug='mains', title='Mains')
        self.item1 = MenuItem.objects.create(
            title='Grilled Fish', price='12.50', featured=True, category=self.category
        )
        self.item2 = MenuItem.objects.create(
            title='Lemon Chicken', price='10.00', featured=False, category=self.category
        )

    def test_public_can_list_menu_items(self):
        response = self.client.get('/api/menu-items')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data['results']), 2)

    def test_customer_cannot_create_menu_item(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.post(
            '/api/menu-items',
            {'title': 'Pasta', 'price': '9.00', 'featured': False, 'category': self.category.id},
        )
        self.assertEqual(response.status_code, 403)

    def test_cart_and_order_flow(self):
        self.client.force_authenticate(user=self.user)
        r1 = self.client.post('/api/cart/menu-items', {'menuitem': self.item1.id, 'quantity': 2})
        self.assertEqual(r1.status_code, 201)
        r2 = self.client.post('/api/cart/menu-items', {'menuitem': self.item2.id, 'quantity': 1})
        self.assertEqual(r2.status_code, 201)

        order_res = self.client.post('/api/orders')
        self.assertEqual(order_res.status_code, 201)
        self.assertEqual(len(order_res.data['order_items']), 2)
        self.assertEqual(float(order_res.data['total']), 35.00)
        self.assertEqual(Order.objects.count(), 1)
