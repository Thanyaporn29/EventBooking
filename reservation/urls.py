from django.urls import path
from . import views

app_name = 'reservation'  

urlpatterns = [
    path('', views.venues_list, name='home'),  # หน้า home หลัก
    path('venue/<int:pk>/', views.venue_detail, name='venue_detail'),
    path('venue/<int:pk>/book/', views.booking_create, name='booking_create'),
    path('my-bookings/', views.my_bookings, name='my_bookings'),
    path('booking/<int:pk>/cancel/', views.booking_cancel, name='booking_cancel'),
    path('booking/<int:pk>/edit/', views.booking_edit, name='booking_edit'),
]
