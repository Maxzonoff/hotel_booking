from .views import *
from rest_framework.routers import DefaultRouter
from .auth_views import *
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from django.urls import path, include


router = DefaultRouter()

router.register("hotels", HotelViewSet)
router.register("rooms", RoomViewSet)
router.register("customers", CustomerViewSet)
router.register("bookings", BookingViewSet)
router.register("payments", PaymentViewSet)


urlpatterns = [
    path("auth/register/", RegisterView.as_view(), name="register"),
    path("auth/login/", TokenObtainPairView.as_view(), name="login"),
    path("auth/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("", include(router.urls)),
]
