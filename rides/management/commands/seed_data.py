import random
from datetime import date, time, timedelta
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from rides.models import Ride, RideRequest, Booking

User = get_user_model()

class Command(BaseCommand):
    help = 'Seed the database with sample data'

    def add_arguments(self, parser):
        parser.add_argument('--users', type=int, default=10, help='Number of users to create')
        parser.add_argument('--rides', type=int, default=20, help='Number of rides to create')

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Seeding database with sample data...'))
        
        # Sample data
        locations = [
            'Downtown', 'Airport', 'University', 'Mall', 'Central Station',
            'Business District', 'Suburbs', 'Beach', 'Stadium', 'Hospital'
        ]
        
        car_models = [
            'Toyota Camry', 'Honda Civic', 'BMW 3 Series', 'Mercedes C-Class',
            'Audi A4', 'Volkswagen Passat', 'Nissan Altima', 'Hyundai Elantra'
        ]
        
        # Create users
        users_created = 0
        for i in range(options['users']):
            username = f'user{i+1}'
            if not User.objects.filter(username=username).exists():
                user = User.objects.create_user(
                    username=username,
                    email=f'{username}@example.com',
                    password='password123',
                    first_name=f'User{i+1}',
                    last_name='Test',
                    role=random.choice(['driver', 'rider', 'both']),
                    phone_number=f'+1555{random.randint(1000000, 9999999)}',
                    is_verified=True
                )
                users_created += 1
        
        self.stdout.write(f'Created {users_created} users')
        
        # Create rides
        users = list(User.objects.all())
        rides_created = 0
        
        for i in range(options['rides']):
            driver = random.choice(users)
            pickup = random.choice(locations)
            drop = random.choice(locations)
            
            # Ensure pickup and drop are different
            while drop == pickup:
                drop = random.choice(locations)
            
            # Random date in the next 30 days
            departure_date = date.today() + timedelta(days=random.randint(1, 30))
            departure_time = time(
                hour=random.randint(6, 22),
                minute=random.choice([0, 15, 30, 45])
            )
            
            ride = Ride.objects.create(
                driver=driver,
                pickup_location=pickup,
                drop_location=drop,
                departure_date=departure_date,
                departure_time=departure_time,
                total_seats=random.randint(1, 4),
                price_per_seat=random.randint(5, 50),
                car_model=random.choice(car_models),
                description=f'Comfortable ride from {pickup} to {drop}. Feel free to message me!',
                status='active'
            )
            rides_created += 1
            
            # Create some requests and bookings
            if random.choice([True, False]):  # 50% chance
                potential_passengers = [u for u in users if u != driver]
                if potential_passengers:
                    passenger = random.choice(potential_passengers)
                    seats_requested = random.randint(1, min(2, ride.available_seats))
                    
                    request = RideRequest.objects.create(
                        ride=ride,
                        passenger=passenger,
                        seats_requested=seats_requested,
                        message='Hi, I would like to join your ride!',
                        status=random.choice(['pending', 'accepted', 'rejected'])
                    )
                    
                    # If accepted, create a booking
                    if request.status == 'accepted' and ride.available_seats >= seats_requested:
                        Booking.objects.create(
                            ride=ride,
                            passenger=passenger,
                            seats_booked=seats_requested,
                            total_amount=seats_requested * ride.price_per_seat
                        )
                        ride.available_seats -= seats_requested
                        ride.save()
        
        self.stdout.write(f'Created {rides_created} rides')
        
        # Create admin user if it doesn't exist
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser(
                username='admin',
                email='admin@example.com',
                password='admin123',
                first_name='Admin',
                last_name='User'
            )
            self.stdout.write('Created admin user (username: admin, password: admin123)')
        
        self.stdout.write(self.style.SUCCESS('Database seeding completed!'))
        self.stdout.write(self.style.WARNING('Sample user password: password123'))
        self.stdout.write(self.style.WARNING('Admin credentials - username: admin, password: admin123'))