# from rest_framework import generics, permissions, status
# from rest_framework.exceptions import PermissionDenied
# from rest_framework.response import Response
# from .models import Order
# from .serializers import OrderSerializer, OrderStatusUpdateSerializer
#
#
# class OrderListCreateView(generics.ListCreateAPIView):
#     serializer_class = OrderSerializer
#     permission_classes = [permissions.IsAuthenticated]
#
#     def get_queryset(self):
#         queryset = Order.objects.select_related("customer").prefetch_related("items__product")
#         user = self.request.user
#         if user.is_staff or getattr(user, "role", None) == "seller":
#             return queryset
#         return queryset.filter(customer=user)
#
#
# class OrderDetailView(generics.RetrieveAPIView):
#     serializer_class = OrderSerializer
#     permission_classes = [permissions.IsAuthenticated]
#
#     def get_queryset(self):
#         queryset = Order.objects.select_related("customer").prefetch_related("items__product")
#         user = self.request.user
#         if user.is_staff or getattr(user, "role", None) == "seller":
#             return queryset
#         return queryset.filter(customer=user)
#
#
# class OrderStatusUpdateView(generics.UpdateAPIView):
#     queryset = Order.objects.all()
#     serializer_class = OrderStatusUpdateSerializer
#     permission_classes = [permissions.IsAuthenticated]
#     http_method_names = ["patch", "put"]
#
#     def update(self, request, *args, **kwargs):
#         user = request.user
#         if not (user.is_staff or getattr(user, "role", None) == "seller"):
#             raise PermissionDenied("Buyurtma holatini faqat sotuvchi yoki admin o'zgartira oladi.")
#         kwargs["partial"] = True
#         response = super().update(request, *args, **kwargs)
#         return Response(response.data, status=status.HTTP_200_OK)






from django.urls import path
from .views import OrderDetailView, OrderListCreateView, OrderStatusUpdateView

urlpatterns = [
    path("orders/", OrderListCreateView.as_view(), name="order-list-create"),
    path("orders/<int:pk>/", OrderDetailView.as_view(), name="order-detail"),
    path("orders/<int:pk>/status/", OrderStatusUpdateView.as_view(), name="order-status-update"),
]