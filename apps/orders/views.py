from rest_framework import viewsets
from .models import Order
from .serializers import OrderSerializer


class OrderViewSet(viewsets.ModelViewSet):
    # prefetch_related optimization to avoid N+1 querying when grabbing line items
    queryset = Order.objects.all().prefetch_related("items").order_by("-created_at")
    serializer_class = OrderSerializer
    lookup_field = "public_id"
