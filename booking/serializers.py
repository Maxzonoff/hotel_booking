from rest_framework import serializers
from .models import *
from datetime import date


class RoomSerializer(serializers.ModelSerializer):
    hotel_id = serializers.PrimaryKeyRelatedField(
        queryset=Hotel.objects.all(),
        source="hotel",
        write_only=True,
    )

    class Meta:
        model = Room
        fields = [
            "id",
            "hotel_id",
            "room_number",
            "room_type",
            "price_per_night",
            "available",
        ]
        read_only_fields = ["id"]

    def validate_price_per_night(self, value):
        if value <= 0:
            raise serializers.ValidationError("Цена за ночь должна быть положительной")
        return value


class HotelSerializer(serializers.ModelSerializer):
    rooms = RoomSerializer(
        many=True,
        read_only=True,
    )

    class Meta:
        model = Hotel
        fields = "__all__"
        read_only_fields = ["id"]

    def validate_rating(self, value):
        if not (0 <= value <= 5):
            raise serializers.ValidationError("Рейтинг должен быть от 0 до 5")
        return value


class CustomerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Customer
        fields = "__all__"
        read_only_fields = ["id"]

    def validate_email(self, value):
        if Customer.objects.filter(email=value).exists():
            raise serializers.ValidationError("Клиент с таким email уже существует")
        return value

    def validate_phone(self, value):
        if value and not value.replace("+", "").replace(" ", "").isdigit():
            raise serializers.ValidationError("Некорректный формат телефона")
        return value


class BookingSerializer(serializers.ModelSerializer):
    customer = CustomerSerializer(read_only=True)
    room = RoomSerializer(read_only=True)
    customer_id = serializers.PrimaryKeyRelatedField(
        queryset=Customer.objects.only("id"), source="customer", write_only=True
    )
    room_id = serializers.PrimaryKeyRelatedField(
        queryset=Room.objects.filter(available=True).only("id", "price_per_night"),
        source="room",
        write_only=True,
    )

    class Meta:
        model = Booking
        fields = "__all__"
        read_only_fields = ["id", "total_amount"]

    def validate_booking(self, attrs):
        check_in = attrs.get("check_in_date")
        check_out = attrs.get("check_out_date")
        room_id = attrs.get("room")
        if check_in < date.today():
            raise serializers.ValidationError("Дата заезда не может быть в прошлом.")
        if check_out <= check_in:
            raise serializers.ValidationError(
                "Дата выезда должна быть после даты заезда."
            )
        overlapping_bookings = Booking.objects.filter(
            room=room_id,
            status="confirmed",
            check_in_date__lt=check_out,
            check_out_date__gt=check_in,
        )
        if overlapping_bookings.exists():
            raise serializers.ValidationError(
                "Эта комната уже забронирована на выбранные даты."
            )
        nights = (check_out - check_in).days
        attrs["total_amount"] = room_id.price_per_night * nights
        return attrs


class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = "__all__"
        read_only = ["id", "status"]

    def validate_amount(self, value):
        if value <= 0:
            raise serializers.ValidationError(
                "Сумма платежа должна быть положительной."
            )
        return value

    def validate_payment_date(self, value):
        if value > date.today():
            raise serializers.ValidationError("Дата платежа не может быть в будущем.")
        return value
