"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from config.cinibook import views
urlpatterns = [
    path('', views.home, name='home'),
    path('home/', views.home, name='home'),
    path('admin_register/',views.admin_registeration,name='admin_register'),
    path('admin_login/',views.admin_login, name='admin_login'),
    path('user_register/',views.user_register, name='user_register'),
    path('user_login/',views.user_login, name='user_login'),
    path('addmovie/',views.add_movie, name='addmovie'),
    path('admin_dashboard/',views.admin_dashboard,name='admin_dashboard'),
    path('admin_menu/',views.admin_menu,name='admin_menu'),
    path('book_movie/<int:movie_id>/',views.book_movie,name='book_movie'),
    path('seat_selection/<int:booking_id>/',views.seat_selection,name='seat_selection'),
    path('payment/<int:booking_id>/',views.payment_page,name='payment_page'),
    path('cancel_booking/<int:booking_id>/',views.cancel_booking,name='cancel_booking'),
    path('my_bookings/',views.my_bookings,name='my_bookings'),
    path('logout/',views.user_logout,name='user_logout'),
]

