from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
from django.template.defaultfilters import floatformat
import random
import string

class Ride(models.Model):
    STATUS_CHOICES = (
        ('active', 'Active'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    )
    
    driver = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='rides_offered')
    pickup_location = models.CharField(max_length=255)
    drop_location = models.CharField(max_length=255)
    pickup_latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    pickup_longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    drop_latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    drop_longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    departure_date = models.DateField()
    departure_time = models.TimeField()
    total_seats = models.PositiveIntegerField(validators=[MinValueValidator(1), MaxValueValidator(8)])
    available_seats = models.PositiveIntegerField()
    price_per_seat = models.DecimalField(max_digits=8, decimal_places=2)
    description = models.TextField(blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='active')
    car_model = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.pickup_location} to {self.drop_location} on {self.departure_date}"

    def save(self, *args, **kwargs):
        if not self.pk:
            self.available_seats = self.total_seats
        super().save(*args, **kwargs)

    @property
    def is_full(self):
        return self.available_seats <= 0

    @property
    def is_past_departure(self):
        departure_datetime = timezone.make_aware(
            timezone.datetime.combine(self.departure_date, self.departure_time)
        )
        return timezone.now() > departure_datetime
    
    @property
    def price_per_seat_inr(self):
        """Convert USD to INR for display (1 USD = 83 INR)"""
        return float(self.price_per_seat) * 83
    
    @property
    def price_per_seat_formatted(self):
        """Format price in INR with proper formatting"""
        inr_price = self.price_per_seat_inr
        if inr_price >= 1000:
            return f"₹{inr_price:,.0f}"
        else:
            return f"₹{inr_price:.0f}"

class RideRequest(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
        ('rejected', 'Rejected'),
        ('cancelled', 'Cancelled'),
    )
    
    ride = models.ForeignKey(Ride, on_delete=models.CASCADE, related_name='requests')
    passenger = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='ride_requests')
    seats_requested = models.PositiveIntegerField(validators=[MinValueValidator(1), MaxValueValidator(4)])
    message = models.TextField(blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        unique_together = ['ride', 'passenger']

    def __str__(self):
        return f"{self.passenger.get_full_name()} - {self.ride} ({self.status})"

class Booking(models.Model):
    STATUS_CHOICES = (
        ('confirmed', 'Confirmed'),
        ('pending_otp', 'Pending OTP Verification'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
        ('in_progress', 'In Progress'),
    )
    
    ride = models.ForeignKey(Ride, on_delete=models.CASCADE, related_name='bookings')
    passenger = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='bookings')
    seats_booked = models.PositiveIntegerField()
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='pending_otp')
    otp_code = models.CharField(max_length=6, blank=True, null=True)
    otp_generated_at = models.DateTimeField(blank=True, null=True)
    otp_verified_at = models.DateTimeField(blank=True, null=True)
    pickup_confirmed = models.BooleanField(default=False)
    booking_date = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-booking_date']
        unique_together = ['ride', 'passenger']

    def __str__(self):
        return f"{self.passenger.get_full_name()} - {self.ride} ({self.seats_booked} seats)"

    def generate_otp(self):
        """Generate a 6-digit OTP and set timestamp"""
        self.otp_code = ''.join(random.choices(string.digits, k=6))
        self.otp_generated_at = timezone.now()
        self.save()
        return self.otp_code

    def is_otp_valid(self):
        """Check if OTP is still valid (within 5 minutes)"""
        if not self.otp_generated_at:
            return False
        return timezone.now() - self.otp_generated_at <= timezone.timedelta(minutes=5)

    def verify_otp(self, entered_otp):
        """Verify the entered OTP"""
        if self.otp_code == entered_otp and self.is_otp_valid():
            self.otp_verified_at = timezone.now()
            self.status = 'confirmed'
            self.save()
            return True
        return False
class Feedback(models.Model):
    booking = models.OneToOneField(Booking, on_delete=models.CASCADE, related_name='feedback')
    driver = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='received_feedback')
    passenger = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='given_feedback')
    rating = models.PositiveIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    comment = models.TextField(blank=True, help_text="Optional feedback comment")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        unique_together = ['booking', 'passenger']

    def __str__(self):
        return f"{self.passenger.get_full_name()} rated {self.driver.get_full_name()} - {self.rating} stars"

    @property
    def star_display(self):
        """Return star rating as filled and empty stars"""
        filled_stars = '★' * self.rating
        empty_stars = '☆' * (5 - self.rating)
        return filled_stars + empty_stars