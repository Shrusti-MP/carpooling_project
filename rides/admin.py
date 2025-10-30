from django.contrib import admin
from .models import Ride, RideRequest, Booking, Feedback

@admin.register(Ride)
class RideAdmin(admin.ModelAdmin):
    list_display = ['pickup_location', 'drop_location', 'driver', 'departure_date', 'departure_time', 'total_seats', 'available_seats', 'status']
    list_filter = ['status', 'departure_date', 'created_at']
    search_fields = ['pickup_location', 'drop_location', 'driver__username', 'driver__email']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        (None, {
            'fields': ('driver', 'status')
        }),
        ('Route Information', {
            'fields': ('pickup_location', 'drop_location', 'pickup_latitude', 'pickup_longitude', 'drop_latitude', 'drop_longitude')
        }),
        ('Trip Details', {
            'fields': ('departure_date', 'departure_time', 'total_seats', 'available_seats', 'price_per_seat')
        }),
        ('Additional Information', {
            'fields': ('description', 'car_model')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

@admin.register(RideRequest)
class RideRequestAdmin(admin.ModelAdmin):
    list_display = ['passenger', 'ride', 'seats_requested', 'status', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['passenger__username', 'ride__pickup_location', 'ride__drop_location']
    readonly_fields = ['created_at', 'updated_at']

@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ['passenger', 'ride', 'seats_booked', 'total_amount', 'status', 'booking_date']
    list_filter = ['status', 'booking_date']
    search_fields = ['passenger__username', 'ride__pickup_location', 'ride__drop_location']
    readonly_fields = ['booking_date', 'updated_at']
@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ['passenger', 'driver', 'rating', 'created_at', 'booking']
    list_filter = ['rating', 'created_at']
    search_fields = ['passenger__username', 'driver__username', 'comment']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        (None, {
            'fields': ('booking', 'passenger', 'driver')
        }),
        ('Feedback', {
            'fields': ('rating', 'comment')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )