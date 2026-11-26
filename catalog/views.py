# from django.shortcuts import render
#
# # Create your views here.

from rest_framework import viewsets
from .models import Product
from .permissions import IsSellerOrReadOnly
from .serializers import ProductSerializer


class ProductViewSet(viewsets.ModelViewSet):
    serializer_class = ProductSerializer
    permission_classes = [IsSellerOrReadOnly]

    def get_queryset(self):
        queryset = Product.objects.select_related("owner")
        user = self.request.user
        # Sotuvchi o'z mahsulotlarining barchasini (jumladan nofaolini ham) ko'rishi mumkin
        if user.is_authenticated and (user.is_staff or getattr(user, "role", None) == "seller"):
            return queryset
        return queryset.filter(is_active=True)

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)