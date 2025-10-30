from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.core.paginator import Paginator
from django.core.mail import send_mail
from django.conf import settings
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.db.models import Avg, Count
import requests
import json
from .models import Ride, RideRequest, Booking, Feedback
from .forms import RideCreateForm, RideSearchForm, RideRequestForm, OTPVerificationForm, FeedbackForm

def get_exchange_rate():
    """Get USD to INR exchange rate from free API"""
    try:
        response = requests.get('https://api.exchangerate-api.com/v4/latest/USD', timeout=5)
        data = response.json()
        return data['rates']['INR']
    except:
        # Fallback to fixed rate if API fails
        return 83.0

def convert_usd_to_inr(usd_amount):
    """Convert USD amount to INR"""
    exchange_rate = get_exchange_rate()
    return float(usd_amount) * exchange_rate

def format_inr_price(amount):
    """Format price in INR with proper Indian number formatting"""
    if amount >= 100000:  # 1 lakh
        return f"₹{amount/100000:.1f}L"
    elif amount >= 1000:  # 1 thousand
        return f"₹{amount:,.0f}"
    else:
        return f"₹{amount:.0f}"
def ride_list(request):
    form = RideSearchForm(request.GET)
    rides = Ride.objects.filter(status='active', available_seats__gt=0)
    
    if form.is_valid():
        pickup_location = form.cleaned_data.get('pickup_location')
        drop_location = form.cleaned_data.get('drop_location')
        departure_date = form.cleaned_data.get('departure_date')
        min_seats = form.cleaned_data.get('min_seats')
        
        if pickup_location:
            rides = rides.filter(pickup_location__icontains=pickup_location)
        if drop_location:
            rides = rides.filter(drop_location__icontains=drop_location)
        if departure_date:
            rides = rides.filter(departure_date=departure_date)
        if min_seats:
            rides = rides.filter(available_seats__gte=min_seats)
    
    paginator = Paginator(rides, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'rides/ride_list.html', {
        'form': form,
        'page_obj': page_obj,
        'rides': page_obj.object_list
    })

@login_required
def ride_create(request):
    if request.method == 'POST':
        form = RideCreateForm(request.POST)
        if form.is_valid():
            ride = form.save(commit=False)
            ride.driver = request.user
            ride.save()
            messages.success(request, 'Ride created successfully!')
            return redirect('ride_detail', pk=ride.pk)
    else:
        form = RideCreateForm()
    
    return render(request, 'rides/ride_create.html', {'form': form})

def ride_detail(request, pk):
    ride = get_object_or_404(Ride, pk=pk)
    user_request = None
    user_booking = None
    driver_rating = None
    
    if request.user.is_authenticated:
        try:
            user_request = RideRequest.objects.get(ride=ride, passenger=request.user)
        except RideRequest.DoesNotExist:
            pass
        
        try:
            user_booking = Booking.objects.get(ride=ride, passenger=request.user)
        except Booking.DoesNotExist:
            pass
    
    # Get driver's average rating
    driver_stats = Feedback.objects.filter(driver=ride.driver).aggregate(
        avg_rating=Avg('rating'),
        total_reviews=Count('id')
    )
    driver_rating = {
        'average': round(driver_stats['avg_rating'] or 0, 1),
        'total': driver_stats['total_reviews']
    }
    
    return render(request, 'rides/ride_detail.html', {
        'ride': ride,
        'user_request': user_request,
        'user_booking': user_booking,
        'driver_rating': driver_rating
    })

@login_required
def ride_request(request, pk):
    ride = get_object_or_404(Ride, pk=pk)
    
    if ride.driver == request.user:
        messages.error(request, "You cannot request your own ride.")
        return redirect('ride_detail', pk=pk)
    
    if ride.available_seats <= 0:
        messages.error(request, "This ride is fully booked.")
        return redirect('ride_detail', pk=pk)
    
    # Check if user already has a request or booking
    existing_request = RideRequest.objects.filter(ride=ride, passenger=request.user).first()
    existing_booking = Booking.objects.filter(ride=ride, passenger=request.user).first()
    
    if existing_request:
        messages.info(request, "You have already requested this ride.")
        return redirect('ride_detail', pk=pk)
    
    if existing_booking:
        messages.info(request, "You have already booked this ride.")
        return redirect('ride_detail', pk=pk)
    
    if request.method == 'POST':
        form = RideRequestForm(request.POST, ride=ride)
        if form.is_valid():
            ride_request = form.save(commit=False)
            ride_request.ride = ride
            ride_request.passenger = request.user
            ride_request.save()
            
            # Send notification email to driver
            try:
                send_mail(
                    'New Ride Request',
                    f'{request.user.get_full_name()} has requested {ride_request.seats_requested} seat(s) for your ride from {ride.pickup_location} to {ride.drop_location}.',
                    settings.DEFAULT_FROM_EMAIL,
                    [ride.driver.email],
                    fail_silently=True,
                )
            except:
                pass
            
            messages.success(request, 'Ride request sent successfully!')
            return redirect('ride_detail', pk=pk)
    else:
        form = RideRequestForm(ride=ride)
    
    return render(request, 'rides/ride_request.html', {'form': form, 'ride': ride})

@login_required
def my_rides(request):
    offered_rides = Ride.objects.filter(driver=request.user).order_by('-created_at')
    ride_requests = RideRequest.objects.filter(passenger=request.user).order_by('-created_at')
    bookings = Booking.objects.filter(passenger=request.user).order_by('-booking_date')
    
    # Get completed bookings that can be reviewed
    completed_bookings = bookings.filter(status='completed')
    bookings_needing_feedback = []
    
    for booking in completed_bookings:
        try:
            # Check if feedback already exists
            Feedback.objects.get(booking=booking, passenger=request.user)
        except Feedback.DoesNotExist:
            # No feedback exists, add to list
            bookings_needing_feedback.append(booking)
    
    return render(request, 'rides/my_rides.html', {
        'offered_rides': offered_rides,
        'ride_requests': ride_requests,
        'bookings': bookings,
        'bookings_needing_feedback': bookings_needing_feedback
    })

@login_required
def manage_requests(request, pk):
    ride = get_object_or_404(Ride, pk=pk, driver=request.user)
    requests = RideRequest.objects.filter(ride=ride, status='pending')
    
    return render(request, 'rides/manage_requests.html', {
        'ride': ride,
        'requests': requests
    })

@login_required
@require_POST
def handle_request(request, pk, action):
    ride_request = get_object_or_404(RideRequest, pk=pk, ride__driver=request.user)
    
    if action == 'accept':
        if ride_request.ride.available_seats >= ride_request.seats_requested:
            ride_request.status = 'accepted'
            ride_request.save()
            
            # Create booking
            booking = Booking.objects.create(
                ride=ride_request.ride,
                passenger=ride_request.passenger,
                seats_booked=ride_request.seats_requested,
                total_amount=ride_request.seats_requested * ride_request.ride.price_per_seat,
                status='pending_otp'
            )
            
            # Generate and send OTP
            otp_code = booking.generate_otp()
            send_otp_email(booking, otp_code)
            
            # Update available seats
            ride_request.ride.available_seats -= ride_request.seats_requested
            ride_request.ride.save()
            
            messages.success(request, 'Ride request accepted! OTP has been sent to the rider\'s email.')
        else:
            messages.error(request, 'Not enough seats available.')
    
    elif action == 'reject':
        ride_request.status = 'rejected'
        ride_request.save()
        
        # Send rejection email
        try:
            send_mail(
                'Ride Request Rejected',
                f'Your ride request for {ride_request.ride} has been rejected.',
                settings.DEFAULT_FROM_EMAIL,
                [ride_request.passenger.email],
                fail_silently=True,
            )
        except:
            pass
        
        messages.info(request, 'Ride request rejected.')
    
    return redirect('manage_requests', pk=ride_request.ride.pk)

@login_required
@require_POST
def cancel_booking(request, pk):
    booking = get_object_or_404(Booking, pk=pk, passenger=request.user)
    
    if booking.status != 'cancelled':
        booking.status = 'cancelled'
        booking.save()
        
        # Restore available seats
        booking.ride.available_seats += booking.seats_booked
        booking.ride.save()
        
        messages.success(request, 'Booking cancelled successfully!')
    
    return redirect('my_rides')

@login_required
def dashboard(request):
    user_role = request.user.role
    
    if user_role == 'driver':
        # Driver dashboard
        offered_rides = Ride.objects.filter(driver=request.user)
        active_rides = offered_rides.filter(status='active')
        total_earnings = sum(booking.total_amount for booking in Booking.objects.filter(ride__driver=request.user, status__in=['confirmed', 'completed']))
        pending_verifications = Booking.objects.filter(ride__driver=request.user, status='pending_otp')
        
        # Driver rating stats
        driver_stats = Feedback.objects.filter(driver=request.user).aggregate(
            avg_rating=Avg('rating'),
            total_reviews=Count('id')
        )
        
        context = {
            'user_role': 'driver',
            'offered_rides_count': offered_rides.count(),
            'active_rides_count': active_rides.count(),
            'total_earnings': total_earnings,
            'pending_verifications_count': pending_verifications.count(),
            'recent_rides': offered_rides[:5],
            'pending_verifications': pending_verifications[:5],
            'driver_rating': {
                'average': round(driver_stats['avg_rating'] or 0, 1),
                'total': driver_stats['total_reviews']
            }
        }
    else:
        # Rider dashboard
        user_bookings = Booking.objects.filter(passenger=request.user)
        pending_requests = RideRequest.objects.filter(passenger=request.user, status='pending')
        pending_otp_bookings = user_bookings.filter(status='pending_otp')
        confirmed_bookings = user_bookings.filter(status__in=['confirmed', 'completed'])
        
        # Completed bookings that need feedback
        completed_bookings = user_bookings.filter(status='completed')
        bookings_needing_feedback = []
        
        for booking in completed_bookings:
            try:
                Feedback.objects.get(booking=booking, passenger=request.user)
            except Feedback.DoesNotExist:
                bookings_needing_feedback.append(booking)
        
        context = {
            'user_role': 'rider',
            'user_bookings_count': user_bookings.count(),
            'pending_requests_count': pending_requests.count(),
            'pending_otp_count': pending_otp_bookings.count(),
            'confirmed_bookings_count': confirmed_bookings.count(),
            'recent_bookings': user_bookings[:5],
            'pending_requests_list': pending_requests[:5],
            'bookings_needing_feedback': bookings_needing_feedback[:3]
        }
    
    return render(request, 'rides/dashboard.html', context)

@login_required
def verify_otp(request, booking_id):
    booking = get_object_or_404(Booking, pk=booking_id, ride__driver=request.user)
    
    if booking.status != 'pending_otp':
        messages.info(request, 'This booking has already been processed.')
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = OTPVerificationForm(request.POST)
        if form.is_valid():
            entered_otp = form.cleaned_data['otp_code']
            
            if booking.verify_otp(entered_otp):
                # Send confirmation email to passenger
                send_confirmation_email(booking)
                messages.success(request, 'OTP verified successfully! Ride confirmed.')
                return redirect('dashboard')
            else:
                if not booking.is_otp_valid():
                    messages.error(request, 'OTP has expired. Please ask the rider to request a new booking.')
                else:
                    messages.error(request, 'Invalid OTP. Please try again.')
    else:
        form = OTPVerificationForm()
    
    return render(request, 'rides/verify_otp.html', {
        'form': form,
        'booking': booking,
        'otp_valid': booking.is_otp_valid()
    })

@login_required
def resend_otp(request, booking_id):
    booking = get_object_or_404(Booking, pk=booking_id)
    
    # Check if user is authorized (either the passenger or the driver)
    if request.user != booking.passenger and request.user != booking.ride.driver:
        messages.error(request, 'You are not authorized to resend OTP for this booking.')
        return redirect('dashboard')
    
    if booking.status == 'pending_otp':
        otp_code = booking.generate_otp()
        send_otp_email(booking, otp_code)
        messages.success(request, 'New OTP has been sent to the rider\'s email.')
    else:
        messages.info(request, 'This booking has already been processed.')
    
    return redirect('dashboard')

@login_required
def give_feedback(request, booking_id):
    booking = get_object_or_404(Booking, pk=booking_id, passenger=request.user, status='completed')
    
    # Check if feedback already exists
    try:
        existing_feedback = Feedback.objects.get(booking=booking, passenger=request.user)
        messages.info(request, 'You have already provided feedback for this ride.')
        return redirect('my_rides')
    except Feedback.DoesNotExist:
        pass
    
    if request.method == 'POST':
        form = FeedbackForm(request.POST)
        if form.is_valid():
            feedback = form.save(commit=False)
            feedback.booking = booking
            feedback.driver = booking.ride.driver
            feedback.passenger = request.user
            feedback.save()
            
            messages.success(request, 'Thank you for your feedback!')
            return redirect('my_rides')
    else:
        form = FeedbackForm()
    
    return render(request, 'rides/give_feedback.html', {
        'form': form,
        'booking': booking,
        'ride': booking.ride
    })

@login_required
@require_POST
def mark_ride_completed(request, booking_id):
    booking = get_object_or_404(Booking, pk=booking_id, ride__driver=request.user)
    
    if booking.status == 'confirmed':
        booking.status = 'completed'
        booking.save()
        
        # Also mark the ride as completed if all bookings are completed
        ride = booking.ride
        all_bookings = ride.bookings.exclude(status='cancelled')
        if all_bookings.filter(status='completed').count() == all_bookings.count():
            ride.status = 'completed'
            ride.save()
        
        messages.success(request, 'Ride marked as completed!')
    
    return redirect('dashboard')
def send_otp_email(booking, otp_code):
    """Send OTP email to the passenger"""
    try:
        subject = f'Ride Confirmation OTP - {booking.ride.pickup_location} to {booking.ride.drop_location}'
        html_message = render_to_string('rides/otp_email.html', {
            'booking': booking,
            'otp_code': otp_code,
            'ride': booking.ride
        })
        plain_message = strip_tags(html_message)
        
        send_mail(
            subject,
            plain_message,
            settings.DEFAULT_FROM_EMAIL,
            [booking.passenger.email],
            html_message=html_message,
            fail_silently=False,
        )
    except Exception as e:
        print(f"Error sending OTP email: {e}")

def send_confirmation_email(booking):
    """Send confirmation email after OTP verification"""
    try:
        subject = f'Ride Confirmed - {booking.ride.pickup_location} to {booking.ride.drop_location}'
        html_message = render_to_string('rides/confirmation_email.html', {
            'booking': booking,
            'ride': booking.ride
        })
        plain_message = strip_tags(html_message)
        
        send_mail(
            subject,
            plain_message,
            settings.DEFAULT_FROM_EMAIL,
            [booking.passenger.email],
            html_message=html_message,
            fail_silently=False,
        )
    except Exception as e:
        print(f"Error sending confirmation email: {e}")