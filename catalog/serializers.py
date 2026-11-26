from rest_framework import serializers
from .models import Product


class ProductSerializer(serializers.ModelSerializer):
    owner_username = serializers.CharField(source="owner.username", read_only=True)

    class Meta:
        model = Product
        fields = (
            "id",
            "owner",
            "owner_username",
            "name",
            "description",
            "price",
            "stock",
            "is_active",
            "created_at",
        )
        read_only_fields = ("id", "owner", "owner_username", "created_at")

    def validate_price(self, value):
        if value <= 0:
            raise serializers.ValidationError("Mahsulot narxi 0 dan katta bo'lishi kerak.")
        return value