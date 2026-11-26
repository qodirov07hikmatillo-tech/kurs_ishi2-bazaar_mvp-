from decimal import Decimal
from django.db import transaction
from rest_framework import serializers
from catalog.models import Product
from .models import Order, OrderItem


class OrderItemCreateSerializer(serializers.Serializer):
    product_id = serializers.IntegerField()
    quantity = serializers.IntegerField(min_value=1)


class OrderItemReadSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source="product.name", read_only=True)

    class Meta:
        model = OrderItem
        fields = ("id", "product", "product_name", "quantity", "unit_price")


class OrderSerializer(serializers.ModelSerializer):
    customer_username = serializers.CharField(source="customer.username", read_only=True)
    items = OrderItemReadSerializer(many=True, read_only=True)
    order_items = OrderItemCreateSerializer(many=True, write_only=True, required=False)

    class Meta:
        model = Order
        fields = (
            "id",
            "customer",
            "customer_username",
            "status",
            "total_price",
            "items",
            "order_items",
            "created_at",
        )
        read_only_fields = ("id", "customer", "customer_username", "total_price", "created_at")

    def validate_order_items(self, value):
        if not value:
            raise serializers.ValidationError("Kamida bitta mahsulot tanlanishi kerak.")
        return value

    @transaction.atomic
    def create(self, validated_data):
        raw_items = validated_data.pop("order_items", None)
        if not raw_items:
            raise serializers.ValidationError({"order_items": "Kamida bitta mahsulot kiriting."})

        customer = self.context["request"].user
        order = Order.objects.create(customer=customer, status=Order.Status.PENDING)
        total = Decimal("0.00")

        for item_data in raw_items:
            product_id = item_data["product_id"]
            quantity = item_data["quantity"]

            try:
                product = Product.objects.select_for_update().get(id=product_id, is_active=True)
            except Product.DoesNotExist:
                raise serializers.ValidationError(
                    {"order_items": f"ID={product_id} bo'lgan faol mahsulot topilmadi."}
                )

            if product.stock < quantity:
                raise serializers.ValidationError(
                    {
                        "order_items": (
                            f"'{product.name}' mahsulotidan omborda yetarli qoldiq yo'q "
                            f"(mavjud: {product.stock}, so'ralgan: {quantity})."
                        )
                    }
                )

            product.stock -= quantity
            product.save(update_fields=["stock"])

            unit_price = product.price
            OrderItem.objects.create(
                order=order,
                product=product,
                quantity=quantity,
                unit_price=unit_price,
            )
            total += unit_price * quantity

        order.total_price = total
        order.save(update_fields=["total_price"])
        return order


class OrderStatusUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Order
        fields = ("status",)