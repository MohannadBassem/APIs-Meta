from datetime import date
from decimal import Decimal

from django.contrib.auth.models import Group, User
from django.db import transaction
from django.shortcuts import get_object_or_404
from rest_framework import generics, status, viewsets
from rest_framework.permissions import IsAdminUser, IsAuthenticated
from rest_framework.response import Response

from .models import Cart, Category, MenuItem, Order, OrderItem
from .serializers import (
    SerialsOfCart,
    SerialsOfCategory,
    SerialsOfCustomers,
    SerialsOfItems,
    SerialsOfOrders,
)


def is_manager(user):
    return user.is_authenticated and (
        user.is_superuser or user.groups.filter(name='Manager').exists()
    )


def is_delivery_crew(user):
    return user.is_authenticated and user.groups.filter(name='Delivery crew').exists()


class ViewCategory(generics.ListCreateAPIView):
    queryset = Category.objects.all()
    serializer_class = SerialsOfCategory
    search_fields = ['title']

    def get_permissions(self):
        if self.request.method != 'GET':
            return [IsAuthenticated(), IsAdminUser()]
        return []


class ViewItems(generics.ListCreateAPIView):
    queryset = MenuItem.objects.select_related('category').all()
    serializer_class = SerialsOfItems
    search_fields = ['title', 'category__title']
    ordering_fields = ['price', 'title']

    def get_permissions(self):
        if self.request.method != 'GET':
            return [IsAuthenticated(), IsAdminUser()]
        return []


class ViewSingleItem(generics.RetrieveUpdateDestroyAPIView):
    queryset = MenuItem.objects.select_related('category').all()
    serializer_class = SerialsOfItems

    def get_permissions(self):
        if self.request.method != 'GET':
            return [IsAuthenticated(), IsAdminUser()]
        return []


class ViewOrdersCart(generics.ListCreateAPIView):
    serializer_class = SerialsOfCart
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Cart.objects.select_related('menuitem').filter(user=self.request.user)

    def delete(self, request, *args, **kwargs):
        Cart.objects.filter(user=request.user).delete()
        return Response({"message": "Cart cleared successfully."}, status=status.HTTP_200_OK)


class ViewOrder(generics.ListCreateAPIView):
    serializer_class = SerialsOfOrders
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        base_qs = Order.objects.prefetch_related('order__menuitem')
        if is_manager(user):
            return base_qs.all()
        if is_delivery_crew(user):
            return base_qs.filter(delivery_crew=user)
        return base_qs.filter(user=user)

    @transaction.atomic
    def create(self, request, *args, **kwargs):
        cart_items = list(
            Cart.objects.select_related('menuitem').filter(user=request.user)
        )
        if not cart_items:
            return Response(
                {"message": "No items in the cart."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        total = sum((item.price for item in cart_items), Decimal('0.00'))
        order = Order.objects.create(
            user=request.user,
            total=total,
            date=date.today(),
        )

        OrderItem.objects.bulk_create(
            [
                OrderItem(
                    order=order,
                    menuitem=item.menuitem,
                    quantity=item.quantity,
                    price=item.price,
                )
                for item in cart_items
            ]
        )

        Cart.objects.filter(user=request.user).delete()

        serializer = self.get_serializer(order)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class ViewOneOrder(generics.RetrieveUpdateDestroyAPIView):
    queryset = Order.objects.prefetch_related('order__menuitem').all()
    serializer_class = SerialsOfOrders
    permission_classes = [IsAuthenticated]

    def get_object(self):
        order = super().get_object()
        user = self.request.user
        if not (is_manager(user) or order.user == user or order.delivery_crew == user):
            self.permission_denied(self.request, message="You do not have access to this order.")
        return order

    def patch(self, request, *args, **kwargs):
        user = request.user
        order = self.get_object()
        if is_manager(user):
            return super().partial_update(request, *args, **kwargs)
        if is_delivery_crew(user) and order.delivery_crew == user:
            if 'status' not in request.data:
                return Response(
                    {"message": "Delivery crew can only update the 'status' field."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            order.status = bool(request.data['status'])
            order.save(update_fields=['status'])
            return Response(self.get_serializer(order).data)
        return Response(
            {"message": "You do not have permission to update this order."},
            status=status.HTTP_403_FORBIDDEN,
        )

    def destroy(self, request, *args, **kwargs):
        if not is_manager(request.user):
            return Response(
                {"message": "Only managers can delete orders."},
                status=status.HTTP_403_FORBIDDEN,
            )
        return super().destroy(request, *args, **kwargs)


class ViewGroups(viewsets.ViewSet):
    permission_classes = [IsAdminUser]

    def list(self, request):
        users = User.objects.filter(groups__name='Manager')
        return Response(SerialsOfCustomers(users, many=True).data)

    def create(self, request):
        username = request.data.get('username')
        if not username:
            return Response(
                {"message": "username is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        user = get_object_or_404(User, username=username)
        managers, _ = Group.objects.get_or_create(name='Manager')
        managers.user_set.add(user)
        return Response({"message": "User added to Manager group."}, status=status.HTTP_201_CREATED)

    def destroy(self, request):
        username = request.data.get('username')
        if not username:
            return Response(
                {"message": "username is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        user = get_object_or_404(User, username=username)
        managers, _ = Group.objects.get_or_create(name='Manager')
        managers.user_set.remove(user)
        return Response({"message": "User removed from Manager group."}, status=status.HTTP_200_OK)


class WorkersView(viewsets.ViewSet):
    permission_classes = [IsAuthenticated]

    def list(self, request):
        if not is_manager(request.user):
            return Response({"message": "Forbidden."}, status=status.HTTP_403_FORBIDDEN)
        users = User.objects.filter(groups__name='Delivery crew')
        return Response(SerialsOfCustomers(users, many=True).data)

    def create(self, request):
        if not is_manager(request.user):
            return Response({"message": "Forbidden."}, status=status.HTTP_403_FORBIDDEN)
        username = request.data.get('username')
        if not username:
            return Response(
                {"message": "username is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        user = get_object_or_404(User, username=username)
        delivery_crew, _ = Group.objects.get_or_create(name='Delivery crew')
        delivery_crew.user_set.add(user)
        return Response(
            {"message": "User added to Delivery crew."},
            status=status.HTTP_201_CREATED,
        )

    def destroy(self, request):
        if not is_manager(request.user):
            return Response({"message": "Forbidden."}, status=status.HTTP_403_FORBIDDEN)
        username = request.data.get('username')
        if not username:
            return Response(
                {"message": "username is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        user = get_object_or_404(User, username=username)
        delivery_crew, _ = Group.objects.get_or_create(name='Delivery crew')
        delivery_crew.user_set.remove(user)
        return Response(
            {"message": "User removed from Delivery crew."},
            status=status.HTTP_200_OK,
        )
