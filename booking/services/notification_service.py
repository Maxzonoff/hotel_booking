class NotificationService:
    @staticmethod
    def send_booking_created(booking):
        # TODO: отправка email, push или SMS клиенту и администратору
        print(f"[Notification] Бронирование создано: {booking}")

    @staticmethod
    def send_booking_cancelled(booking):
        # TODO: отправка уведомления об отмене
        print(f"[Notification] Бронирование отменено: {booking}")

    @staticmethod
    def send_payment_created(payment):
        # TODO: отправка уведомления о платеже
        print(f"[Notification] Платеж создан: {payment}")

    @staticmethod
    def send_payment_refunded(payment):
        # TODO: отправка уведомления о возврате
        print(f"[Notification] Платеж возвращён: {payment}")
