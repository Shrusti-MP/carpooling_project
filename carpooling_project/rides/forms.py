from django import forms
from django.core.exceptions import ValidationError
from django.utils import timezone
from .models import Ride, RideRequest, Feedback

class RideCreateForm(forms.ModelForm):
    class Meta:
        model = Ride
        fields = ['pickup_location', 'drop_location', 'departure_date', 'departure_time', 
                 'total_seats', 'price_per_seat', 'description', 'car_model']
        widgets = {
            'departure_date': forms.DateInput(attrs={'type': 'date'}),
            'departure_time': forms.TimeInput(attrs={'type': 'time'}),
            'description': forms.Textarea(attrs={'rows': 3}),
            'pickup_location': forms.TextInput(attrs={'placeholder': 'e.g., Downtown, City Center'}),
            'drop_location': forms.TextInput(attrs={'placeholder': 'e.g., IGI Airport, Delhi'}),
            'price_per_seat': forms.NumberInput(attrs={'placeholder': 'Enter price in USD (will show as INR)', 'step': '0.01'}),
        }

    def clean_departure_date(self):
        departure_date = self.cleaned_data['departure_date']
        if departure_date < timezone.now().date():
            raise ValidationError("Departure date cannot be in the past.")
        return departure_date

    def clean_total_seats(self):
        total_seats = self.cleaned_data['total_seats']
        if total_seats < 1 or total_seats > 8:
            raise ValidationError("Total seats must be between 1 and 8.")
        return total_seats

class RideSearchForm(forms.Form):
    pickup_location = forms.CharField(
        max_length=255, 
        required=False,
        widget=forms.TextInput(attrs={'placeholder': 'Pickup location'})
    )
    drop_location = forms.CharField(
        max_length=255, 
        required=False,
        widget=forms.TextInput(attrs={'placeholder': 'Drop location'})
    )
    departure_date = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'type': 'date'})
    )
    min_seats = forms.IntegerField(
        required=False,
        min_value=1,
        max_value=8,
        widget=forms.NumberInput(attrs={'placeholder': 'Min seats needed'})
    )

class RideRequestForm(forms.ModelForm):
    class Meta:
        model = RideRequest
        fields = ['seats_requested', 'message']
        widgets = {
            'message': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Optional message to the driver'}),
        }

    def __init__(self, *args, ride=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.ride = ride
        if ride:
            self.fields['seats_requested'].widget.attrs['max'] = ride.available_seats

    def clean_seats_requested(self):
        seats_requested = self.cleaned_data['seats_requested']
        if self.ride and seats_requested > self.ride.available_seats:
            raise ValidationError(f"Only {self.ride.available_seats} seats are available.")
        return seats_requested

class OTPVerificationForm(forms.Form):
    otp_code = forms.CharField(
        max_length=6,
        min_length=6,
        widget=forms.TextInput(attrs={
            'class': 'form-control text-center',
            'placeholder': '000000',
            'style': 'font-size: 2rem; letter-spacing: 0.5rem;',
            'maxlength': '6',
            'pattern': '[0-9]{6}',
            'autocomplete': 'off'
        }),
        help_text='Enter the 6-digit OTP sent to the rider\'s email'
    )

    def clean_otp_code(self):
        otp_code = self.cleaned_data['otp_code']
        if not otp_code.isdigit():
            raise ValidationError("OTP must contain only numbers.")
        return otp_code
class FeedbackForm(forms.ModelForm):
    class Meta:
        model = Feedback
        fields = ['rating', 'comment']
        widgets = {
            'rating': forms.HiddenInput(),
            'comment': forms.Textarea(attrs={
                'rows': 4,
                'placeholder': 'Share your experience with this driver (optional)',
                'class': 'form-control'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['comment'].required = False
        self.fields['rating'].required = True