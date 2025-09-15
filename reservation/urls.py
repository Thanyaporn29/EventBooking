# reservation/urls.py
from django.urls import path
from . import views

# ไม่ต้อง namespace ก็ได้ เพื่อให้เทมเพลตที่เรียก {% url 'home' %} ใช้ต่อได้
urlpatterns = [
    path('', views.venues_list, name='home'),                # หน้าแรก (ต้องล็อกอิน)
    path('venue/<int:pk>/', views.venue_detail, name='venue_detail'),
    path('venue/<int:pk>/book/', views.booking_create, name='booking_create'),
    path('my-bookings/', views.my_bookings, name='my_bookings'),

    path('booking/<int:pk>/cancel/', views.booking_cancel, name='booking_cancel'),
]
