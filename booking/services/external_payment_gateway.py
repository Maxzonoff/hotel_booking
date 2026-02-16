class ExternalPaymentGateway:
    @staticmethod
    def confirm_payment(payment):
        # TODO: интеграция с реальной платежной системой
        print(f"[PaymentGateway] Подтверждаем платеж {payment.id}")

    @staticmethod
    def refund(payment):
        # TODO: интеграция для возврата денег
        print(f"[PaymentGateway] Возврат платежа {payment.id}")
