from django.contrib.auth.models import User
from rest_framework import serializers

from .models import Cart, Category, MenuItem, Order, OrderItem


class SerialsOfCategory(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'title', 'slug']


class SerialsOfItems(serializers.ModelSerializer):
    category_title = serializers.ReadOnlyField(source='category.title')

    class Meta:
        model = MenuItem
        fields = ['id', 'title', 'price', 'featured', 'category', 'category_title']


class SerialsOfCart(serializers.ModelSerializer):
    user = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(),
        default=serializers.CurrentUserDefault(),
    )
    unit_price = serializers.DecimalField(max_digits=6, decimal_places=2, read_only=True)
    price = serializers.DecimalField(max_digits=6, decimal_places=2, read_only=True)

    def validate_quantity(self, value):
        if value <= 0:
            raise serializers.ValidationError("Quantity must be at least 1.")
        return value

    def validate(self, attrs):
        menuitem = attrs.get('menuitem')
        quantity = attrs.get('quantity')
        if menuitem is not None and quantity is not None:
            attrs['unit_price'] = menuitem.price
            attrs['price'] = quantity * menuitem.price
        return attrs

    class Meta:
        model = Cart
        fields = ['id', 'user', 'menuitem', 'unit_price', 'quantity', 'price']


class SerialsOfOrderedItems(serializers.ModelSerializer):
    menuitem_title = serializers.ReadOnlyField(source='menuitem.title')

    class Meta:
        model = OrderItem
        fields = ['order', 'menuitem', 'menuitem_title', 'quantity', 'price']


class SerialsOfOrders(serializers.ModelSerializer):
    order_items = SerialsOfOrderedItems(many=True, read_only=True, source='order')

    class Meta:
        model = Order
        fields = ['id', 'user', 'delivery_crew', 'status', 'date', 'total', 'order_items']


class SerialsOfCustomers(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email']
