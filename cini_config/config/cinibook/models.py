from django.db import models
from django.contrib.auth.models import User

class Movie(models.Model):
    movie_name = models.CharField(max_length=100)
    description = models.TextField()
    language = models.CharField(max_length=50)
    duration = models.IntegerField()
    release_date = models.DateField()
    image = models.ImageField(upload_to='movie_images/', blank=True, null=True)
    Ticket_price = models.IntegerField(default=150)
    show_time_1=models.TimeField(null=True,blank=True)
    show_time_2=models.TimeField(null=True,blank=True)
    show_time_3=models.TimeField(null=True,blank=True)
    show_time_4=models.TimeField(null=True,blank=True)

    def __str__(self):
        return self.movie_name


class Booking(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE)
    booking_date = models.DateTimeField(auto_now_add=True)
    show_date=models.DateField()
    show_time=models.TimeField()
    ticket_count = models.IntegerField()
    total_price = models.IntegerField()
    status=models.CharField(max_length=20, default='Pending')
    

    def __str__(self):
        return self.user.username

class Seat(models.Model):
    booking = models.ForeignKey(
        Booking,
        on_delete=models.CASCADE,
        related_name='seats'
    )

    seat_number = models.CharField(max_length=5)

    def __str__(self):
        return self.seat_number
