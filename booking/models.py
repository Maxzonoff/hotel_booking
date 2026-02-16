from django.db import models


class Hotel(models.Model):
    name = models.CharField(max_length=255, unique=True)
    description = models.TextField(null=True, blank=True)
    address = models.CharField(max_length=255, unique=True)
    phone = models.CharField(max_length=15, null=True, blank=True)
    rating = models.FloatField(default=0.0)

    class Meta:
        indexes = [models.Index(fields=["name"])]

    def __str__(self):
        return self.name


class Room(models.Model):
    hotel = models.ForeignKey(Hotel, related_name="rooms", on_delete=models.CASCADE)
    room_number = models.CharField(max_length=10, unique=True)
    room_type = models.CharField(max_length=50)
    price_per_night = models.DecimalField(max_digits=8, decimal_places=2)
    available = models.BooleanField(default=True)

    class Meta:
        indexes = [models.Index(fields=["hotel"])]

    def __str__(self):
        return f"{self.room_number} {self.room_type}"


class Customer(models.Model):
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=15, null=True, blank=True)
    address = models.CharField(max_length=255, null=True, blank=True)

    class Meta:
        indexes = [models.Index(fields=["email"])]

    def __str__(self):
        return self.email


class Booking(models.Model):
    room = models.ForeignKey(Room, related_name="bookings", on_delete=models.CASCADE)
    customer = models.ForeignKey(
        Customer, related_name="bookings", on_delete=models.CASCADE
    )
    check_in_date = models.DateField()
    check_out_date = models.DateField()
    total_amount = models.DecimalField(max_digits=8, decimal_places=2)
    status = models.CharField(
        max_length=50,
        choices=[
            ("confirmed", "Confirmed"),
            ("cancelled", "Cancelled"),
            ("pending", "Pending"),
        ],
    )

    class Meta:
        indexes = [
            models.Index(fields=["check_in_date"]),
            models.Index(fields=["room"]),
        ]

    def __str__(self):
        return f"{self.customer} {self.room.room_number}"


class Payment(models.Model):
    booking = models.OneToOneField(Booking, on_delete=models.CASCADE)
    payment_date = models.DateField()
    amount = models.DecimalField(max_digits=8, decimal_places=2)
    status = models.CharField(
        max_length=50, choices=[("paid", "Paid"), ("unpaid", "Unpaid")]
    )

    def __str__(self):
        return f"{self.booking.id} {self.status}"

    class Meta:
        indexes = [models.Index(fields=["payment_date"])]
