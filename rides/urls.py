from django.urls import path
from . import views

urlpatterns = [
    # 🌐 Public Views
    path('', views.ride_list, name='ride_list'),
    path('<int:pk>/', views.ride_detail, name='ride_detail'),

    # 🚗 Ride Creation & Requests
    path('create/', views.ride_create, name='ride_create'),
    path('<int:pk>/request/', views.ride_request, name='ride_request'),
    path('<int:pk>/manage-requests/', views.manage_requests, name='manage_requests'),
    path('request/<int:pk>/<str:action>/', views.handle_request, name='handle_request'),

    # 📦 Booking Management
    path('booking/<int:pk>/cancel/', views.cancel_booking, name='cancel_booking'),
    path('verify-otp/<int:booking_id>/', views.verify_otp, name='verify_otp'),
    path('resend-otp/<int:booking_id>/', views.resend_otp, name='resend_otp'),
    path('feedback/<int:booking_id>/', views.give_feedback, name='give_feedback'),
    path('complete-ride/<int:booking_id>/', views.mark_ride_completed, name='mark_ride_completed'),

    # 👤 User Dashboard
    path('my-rides/', views.my_rides, name='my_rides'),
    path('dashboard/', views.dashboard, name='dashboard'),
]