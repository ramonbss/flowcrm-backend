from rest_framework import viewsets
from .models import Order
from .serializers import OrderSerializer


class OrderViewSet(viewsets.ModelViewSet):
    # select_related: Contact FK → SQL JOIN (avoids 1 extra query per order)
    # prefetch_related: LineItem reverse FK → separate optimised query (avoids N+1)
    queryset = (
        Order.objects
        .select_related("contact")
        .prefetch_related("items")
        .order_by("-created_at")
    )
    serializer_class = OrderSerializer
    lookup_field = "public_id"
