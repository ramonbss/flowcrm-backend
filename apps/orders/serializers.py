from rest_framework import serializers
from .models import Order, LineItem


class LineItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = LineItem
        fields = ["public_id", "description", "quantity", "unit_price"]
        read_only_fields = ["public_id"]


class OrderSerializer(serializers.ModelSerializer):
    # Removed read_only=True to allow creating line items with the order
    items = LineItemSerializer(many=True, required=False)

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

    def create(self, validated_data):
        items_data = validated_data.pop("items", [])
        order = Order.objects.create(**validated_data)
        
        total_amount = 0
        for item_data in items_data:
            item = LineItem.objects.create(order=order, **item_data)
            total_amount += item.quantity * item.unit_price
            
        if items_data:
            order.total_amount = total_amount
            order.save(update_fields=["total_amount"])
            
        return order

    def update(self, instance, validated_data):
        items_data = validated_data.pop("items", None)
        
        # Update standard fields on the Order instance
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
            
        # Update nested LineItems only if 'items' were provided in the request
        if items_data is not None:
            # For simplicity, we remove existing line items and recreate them
            instance.items.all().delete()
            total_amount = 0
            for item_data in items_data:
                item = LineItem.objects.create(order=instance, **item_data)
                total_amount += item.quantity * item.unit_price
            instance.total_amount = total_amount
            
        instance.save()
        return instance
