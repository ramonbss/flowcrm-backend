from django.urls import path
from .views import MonthlyRevenueReportView, SalesReportView

urlpatterns = [
    path("", SalesReportView.as_view(), name="sales-report"),
    path("monthly/", MonthlyRevenueReportView.as_view(), name="monthly-revenue-report"),
]
