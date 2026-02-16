from datetime import date, datetime
from django.db import transaction
from booking.models import *
from booking.services.external_payment_gateway import ExternalPaymentGateway
from .notification_service import NotificationService


class RoomService:
    @staticmethod
    def is_available(room: Room, check_in: date, check_out: date) -> bool:
        """Проверяем доступность комнаты на даты"""
        return not Booking.objects.filter(
            room=room,
            status="confirmed",
            check_in_date__lt=check_out,
            check_out_date__gt=check_in,
        ).exists()


class BookingService:
    @staticmethod
    def calculate_total(room: Room, check_in: date, check_out: date) -> float:
        """Рассчитываем стоимость бронирования"""
        nights = (check_out - check_in).days
        if nights <= 0:
            raise ValueError("Дата выезда должна быть больше даты заезда!")
        return room.price_per_night * nights

    @staticmethod
    @transaction.atomic
    def create_booking(
        customer: Customer, room: Room, check_in: date, check_out: date
    ) -> Booking:
        """Создаем бронирование в статусе pending"""
        if check_in < date.today():
            raise ValueError("Дата заезда не может быть в прошлом")
        if not RoomService.is_available(room, check_in, check_out):
            raise ValueError("Комната занята на выбранные даты")

        total = BookingService.calculate_total(room, check_in, check_out)
        booking = Booking.objects.create(
            customer=customer,
            room=room,
            check_in_date=check_in,
            check_out_date=check_out,
            total_amount=total,
            status="pending",
        )
        NotificationService.send_booking_created(booking)
        return booking

    @staticmethod
    @transaction.atomic
    def cancel_booking(booking: Booking):
        """Отмена бронирования"""
        if booking.status not in ["pending", "confirmed"]:
            raise ValueError("Бронирование нельзя отменить в текущем статусе")

        booking.status = "canceled"
        booking.save()

        # Если есть оплаченный платеж, можно вернуть через PaymentService
        PaymentService.refund_booking_payment(booking)
        NotificationService.send_booking_cancelled(booking)
        return booking


class PaymentService:
    @staticmethod
    @transaction.atomic
    def create_payment(booking: Booking, amount, payment_date) -> Payment:
        """Оплата бронирования (только один платеж на бронирование)"""
        # Проверяем, есть ли уже платеж
        if hasattr(booking, "payment"):
            raise ValueError("Платеж по этому бронированию уже создан")

        # Проверка суммы
        try:
            amount = float(amount)
        except (TypeError, ValueError):
            raise ValueError("Сумма платежа должна быть числом")
        if amount <= 0:
            raise ValueError("Сумма платежа должна быть положительной")

        # Преобразуем дату из строки в date
        if isinstance(payment_date, str):
            try:
                payment_date = datetime.strptime(payment_date, "%Y-%m-%d").date()
            except ValueError:
                raise ValueError("Неверный формат даты платежа, должно быть YYYY-MM-DD")

        if payment_date > date.today():
            raise ValueError("Дата платежа не может быть в будущем")

        if booking.status == "cancelled":
            raise ValueError("Нельзя оплачивать отмененное бронирование")

        # Создаем платеж
        payment = Payment.objects.create(
            booking=booking, amount=amount, payment_date=payment_date, status="paid"
        )

        # Подтверждаем бронирование
        booking.status = "confirmed"
        booking.save()

        ExternalPaymentGateway.confirm_payment(payment)
        NotificationService.send_payment_created(payment)

        return payment

    @staticmethod
    @transaction.atomic
    def refund_payment(payment: Payment):
        """Возврат платежа и отмена бронирования"""
        if payment.status != "paid":
            raise ValueError("Можно вернуть только оплаченные платежи")

        payment.status = "refunded"
        payment.save()

        booking = payment.booking
        if booking.status != "cancelled":
            booking.status = "cancelled"
            booking.save()

        ExternalPaymentGateway.refund(payment)
        NotificationService.send_payment_refunded(payment)
        return payment

    @staticmethod
    @transaction.atomic
    def refund_booking_payment(booking: Booking):
        """Возврат платежа по бронированию (только один платеж)"""
        if hasattr(booking, "payment") and booking.payment.status == "paid":
            PaymentService.refund_payment(booking.payment)
