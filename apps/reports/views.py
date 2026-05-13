import pandas as pd
from rest_framework.views import APIView
from rest_framework.response import Response

from apps.orders.models import Order


class SalesReportView(APIView):
    """
    GET /api/reports/sales/

    Returns total revenue grouped by contact, sorted highest first.

    Response shape:
        [{"contact_name": "Alice Smith", "total_revenue": 1500.00}, ...]
    """

    def get(self, request):
        qs = Order.objects.select_related("contact").values(
            "contact__first_name",
            "contact__last_name",
            "total_amount",
        )

        df = pd.DataFrame(list(qs))

        if df.empty:
            return Response([])

        df["contact_name"] = df["contact__first_name"] + " " + df["contact__last_name"]

        summary = (
            df.groupby("contact_name")["total_amount"]
            .sum()
            .reset_index()
            .rename(columns={"total_amount": "total_revenue"})
            .sort_values("total_revenue", ascending=False)
        )

        # Convert Decimal columns to float so DRF JSON serialiser is happy
        summary["total_revenue"] = summary["total_revenue"].astype(float)

        return Response(summary.to_dict(orient="records"))


class MonthlyRevenueReportView(APIView):
    """
    GET /api/reports/sales/monthly/

    Returns total revenue aggregated by calendar month, sorted chronologically.

    Response shape:
        [{"month": "2025-01", "total_revenue": 4200.00}, ...]
    """

    def get(self, request):
        qs = Order.objects.values("created_at", "total_amount")

        df = pd.DataFrame(list(qs))

        if df.empty:
            return Response([])

        # Strip timezone info after normalising to UTC — to_period() requires tz-naive
        df["created_at"] = pd.to_datetime(df["created_at"], utc=True).dt.tz_localize(None)

        # Group by year-month period (e.g. "2025-01")
        df["month"] = df["created_at"].dt.to_period("M").astype(str)

        summary = (
            df.groupby("month")["total_amount"]
            .sum()
            .reset_index()
            .rename(columns={"total_amount": "total_revenue"})
            .sort_values("month")  # chronological order
        )

        # Convert Decimal to float for JSON serialisation
        summary["total_revenue"] = summary["total_revenue"].astype(float)

        return Response(summary.to_dict(orient="records"))
