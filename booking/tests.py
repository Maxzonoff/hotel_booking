from django.test import TestCase

data = {
    "name": "test_hotel1",
    "description": "",
    "address": "address1",
    "phone": "7777777",
    "rating": 5,
}

serializer = HotelSerializer(data=data)
serializer.is_valid()
serializer.save()

room_data = {
    "hotel_id": 8,
    "room_number": "123",
    "room_type": "lux",
    "price_per_night": 600000,
    "available": True,
}
serializer = RoomSerializer(data=room_data)
serializer.is_valid()
