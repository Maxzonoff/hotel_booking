from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from rest_framework.viewsets import ModelViewSet
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework import status
from .pagination import StandardResultsSetPagination
from .serializers import *
from .services.booking_service import *
from rest_framework.permissions import (
    AllowAny,
    IsAuthenticated,
    IsAuthenticatedOrReadOnly,
)


class HotelViewSet(ModelViewSet):
    queryset = Hotel.objects.all()
    serializer_class = HotelSerializer
    pagination_class = StandardResultsSetPagination
    permission_classes = []
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ["name", "rating"]
    search_fields = ["name", "description", "address"]
    ordering_fields = ["rating"]


class RoomViewSet(ModelViewSet):
    queryset = Room.objects.select_related("hotel")
    serializer_class = RoomSerializer
    pagination_class = StandardResultsSetPagination
    permission_classes = []
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ["available", "hotel", "room_type"]
    search_fields = ["room_number", "room_type"]
    ordering_fields = ["price_per_night"]


class CustomerViewSet(ModelViewSet):
    queryset = Customer.objects.all()
    serializer_class = CustomerSerializer
    pagination_class = StandardResultsSetPagination
    permission_classes = []
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ["last_name", "email"]
    search_fields = ["last_name", "phone", "email"]
    ordering_fields = ["last_name"]


class BookingViewSet(ModelViewSet):
    queryset = Booking.objects.select_related("room", "customer")
    serializer_class = BookingSerializer
    pagination_class = StandardResultsSetPagination
    permission_classes = [IsAuthenticatedOrReadOnly]  # IsAuthenticatedOrReadOnly
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ["customer", "status"]
    search_fields = ["customer"]
    ordering_fields = ["check_in_date", "status"]

    @action(detail=True, methods=["post"])
    def cancel(self, request, pk=None):
        """Отмена бронирования"""
        booking = self.get_object()
        try:
            BookingService.cancel_booking(booking)
        except ValueError as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(
            {"status": "cancelled", "booking_id": booking.id}, status=status.HTTP_200_OK
        )


class PaymentViewSet(ModelViewSet):
    queryset = Payment.objects.select_related("booking")
    serializer_class = PaymentSerializer
    pagination_class = StandardResultsSetPagination
    permission_classes = []

    @action(detail=True, methods=["post"])
    def pay(self, request, pk=None):
        """Оплата бронирования"""
        booking = self.get_object()
        amount = request.data.get("amount")
        payment_date = request.data.get("payment_date")

        try:
            payment = PaymentService.create_payment(
                booking=booking, amount=amount, payment_date=payment_date
            )
        except ValueError as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

        return Response(
            {
                "payment_id": payment.id,
                "booking_status": booking.status,
                "payment_status": payment.status,
            },
            status=status.HTTP_201_CREATED,
        )

    @action(detail=True, methods=["post"])
    def refund(self, request, pk=None):
        """Возврат платежа"""
        payment = self.get_object()
        try:
            PaymentService.refund_payment(payment)
        except ValueError as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

        return Response(
            {"status": "refunded", "payment_id": payment.id}, status=status.HTTP_200_OK
        )
