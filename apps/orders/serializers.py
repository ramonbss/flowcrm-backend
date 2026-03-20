from rest_framework import serializers
from .models import Order, LineItem


class LineItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = LineItem
        fields = ["public_id", "description", "quantity", "unit_price"]
        read_only_fields = ["public_id"]


class OrderSerializer(serializers.ModelSerializer):
    # many=True because an Order can have multiple items
    items = LineItemSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = [
            "public_id",
            "contact",
            "status",
            "total_amount",
            "notes",
            "items",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["public_id", "created_at", "updated_at", "total_amount"]
