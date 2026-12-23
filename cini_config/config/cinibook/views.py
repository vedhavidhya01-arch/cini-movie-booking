from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.shortcuts import render,redirect,get_object_or_404
from datetime import datetime
from django.contrib.auth import logout


from .models import Movie,Booking,Seat
from django.core.mail import send_mail


def home(request):
    movies = Movie.objects.all()
    for movie in movies:
        print(movie.movie_name,movie.image.name)
    return render(request,'home.html',{'movies':movies})



def admin_registeration(request):
    if request.method == "POST":

        full_name = request.POST.get('full_name')
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        User.objects.create_user(
            first_name=full_name,
            username=username,
            email=email,
            password=password,
            is_staff=True
        )

        return redirect('admin_login')

    return render(request, 'admin_register.html')



def admin_login(request):
    if request.method == "POST":

        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None and user.is_staff:
            login(request, user)
            return redirect('admin_menu')

        return render(request, 'login.html', {
            'error': 'Invalid admin username or password'
        })

    return render(request, 'login.html')




def user_register(request):
    if request.method == "POST":

        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        if User.objects.filter(username=username).exists():
            return render(request, 'user_register.html', {
                'error': 'Username already exists'
            })

        if password != confirm_password:
            return render(request, 'user_register.html', {
                'error': 'Passwords do not match'
            })

        User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        return redirect('user_login')

    return render(request, 'user_register.html')



def user_login(request):
    if request.method == "POST":

        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None and not user.is_staff:
            login(request, user)
            return redirect('home')

        return render(request, 'user_login.html', {
            'error': 'Invalid username or password'
        })

    return render(request, 'user_login.html')



@login_required(login_url='admin_login')
def add_movie(request):

    if not request.user.is_staff:
        return redirect('home')

    if request.method == "POST":

        movie_name = request.POST.get('movie_name')
        description = request.POST.get('description')
        language = request.POST.get('language')
        duration = request.POST.get('duration')
        release_date = request.POST.get('release_date')
        image = request.FILES.get('image')
        Ticket_price=request.POST.get('Ticket_price')
        show_time_1=request.POST.get('show_time_1')
        show_time_2=request.POST.get('show_time_2')
        show_time_3=request.POST.get('show_time_3')
        show_time_4=request.POST.get('show_time_4')

        Movie.objects.create(
            movie_name=movie_name,
            description=description,
            language=language,
            duration=duration,
            release_date=release_date,
            image=image,
            Ticket_price=Ticket_price,
            show_time_1=show_time_1,
            show_time_2=show_time_2,
            show_time_3=show_time_3,
            show_time_4=show_time_4
        )

        return redirect('home')

    return render(request, 'addmovie.html')

@login_required(login_url='admin_login')
def admin_dashboard(request):
    if not request.user.is_staff:
        return redirect('home')
    bookings=Booking.objects.all().order_by('-booking_date')
    users=User.objects.filter(is_staff=False)
    return render(request,'admin_dashboard.html',{ 'bookings':bookings, 'users':users})

@login_required(login_url='admin_login')
def admin_menu(request):
    if not request.user.is_staff:
        return redirect('home')
    return render(request,'admin_menu.html')

@login_required(login_url='user_login')
def book_movie(request, movie_id):
    if request.user.is_staff:
        return redirect('home')
    movie = get_object_or_404(Movie, id=movie_id)

    if request.method == "POST":

        show_date = request.POST.get('show_date')
        show_time = request.POST.get('show_time')
        show_time =show_time.replace(".","").strip().upper()
        show_time = datetime.strptime(show_time, "%I %p").time()
        ticket_count = int(request.POST.get('ticket_count'))

        total_price = movie.Ticket_price * ticket_count

        booking = Booking.objects.create(
            user=request.user,
            movie=movie,
            show_date=show_date,
            show_time=show_time,
            ticket_count=ticket_count,
            total_price=total_price
        )

        return redirect('seat_selection', booking_id=booking.id)

    return render(request, 'book_movie.html', {
        'movie': movie
    })
@login_required(login_url='user_login')
def seat_selection(request, booking_id):

    booking = get_object_or_404(Booking, id=booking_id)

    if booking.user != request.user:
        return redirect('home')

    rows = ['A', 'B', 'C', 'D', 'E']
    seats = []

    for row in rows:
        for number in range(1, 9):
            seat_number = f"{row}{number}"
            seats.append(seat_number)

    booked_seats = Seat.objects.filter(
        booking__movie=booking.movie,
        booking__show_date=booking.show_date,
        booking__show_time=booking.show_time,
        booking__status='paid'
    ).values_list('seat_number', flat=True)

    if request.method == "POST":

        selected_seats = request.POST.getlist('selected_seats')

        # Check selected seat count
        if len(selected_seats) != booking.ticket_count:
            messages.error(
                request,
                f"Please select exactly {booking.ticket_count} seats."
            )

        # Check duplicate seat numbers
        elif len(selected_seats) != len(set(selected_seats)):
            messages.error(request, "Duplicate seats are not allowed.")

        # Check already booked seats
        elif any(seat in booked_seats for seat in selected_seats):
            messages.error(request, "One or more seats are already booked.")

        else:
            for seat_number in selected_seats:
                Seat.objects.create(
                    booking=booking,
                    seat_number=seat_number
                )

            messages.success(request, "Seats saved successfully!")

            return redirect('payment_page', booking_id=booking.id)

    return render(request, 'seat_selection.html', {
        'booking': booking,
        'seats': seats,
        'booked_seats': booked_seats
    })
@login_required(login_url='user_login')
def payment_page(request, booking_id):

    booking = get_object_or_404(Booking, id=booking_id)

    if booking.user != request.user:
        return redirect('home')

    if request.method == "POST":

        payment_method = request.POST.get('payment_method')

        if payment_method in ['UPI', 'Card', 'Net Banking']:

            booking.status = 'Paid'
            booking.save()
            send_mail(
                subject='cinibook booking confirmation', message=f"""Hello{booking.user.username},
                Your movie ticket booking is confirmed!
                booking id:{booking.id}
                movie:{booking.movie.movie_name}
                show date:{booking.show_date}
                show time:{booking.show_time}
                Tickets:{booking.ticket_count}
                Total Price:{booking.total_price}
                status:{booking.status}

                Thank you for choosing cinibook!
                """,
            from_email='cinibook@gmail.com',
            recipient_list=[booking.user.email],
            fail_silently=False,
            )
            return render(request, 'booking_success.html', {
                'booking': booking
            })

        messages.error(request, "Please select a payment method.")

    return render(request, 'payment.html', {
        'booking': booking
    })

@login_required(login_url='user_login')
def cancel_booking(request, booking_id):

    booking = get_object_or_404(Booking, id=booking_id)

    if request.method == "POST":

        # Admin can cancel any booking
        if request.user.is_staff:
            booking.status = 'Cancelled'
            booking.save()
            return redirect('admin_dashboard')

        # User can cancel only their own booking
        if booking.user == request.user:
            booking.status = 'Cancelled'
            booking.save()

        return redirect('my_bookings')

    return redirect('admin_dashboard' if request.user.is_staff else 'my_bookings')
@login_required(login_url='user_login')
def my_bookings(request):
    bookings = Booking.objects.filter(user=request.user).order_by('-booking_date')
    return render(request, 'my_bookings.html', {'bookings': bookings})

def user_logout(request):
    logout(request)
    return redirect('home')
