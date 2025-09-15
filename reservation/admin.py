from django.contrib import admin
from .models import Venue, Booking

@admin.register(Venue)
class VenueAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'capacity', 'location')
    search_fields = ('name', 'location')
    list_filter = ('category',)

@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('venue', 'date', 'time_start', 'time_end', 'user', 'status')
    search_fields = ('user__username', 'user__email', 'venue__name')
    list_filter = ('status', 'venue', 'date')
