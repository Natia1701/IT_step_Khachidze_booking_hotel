from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('hotels/', views.hotels_list, name='hotels_list'),
    path('hotel/<int:hotel_id>/', views.hotel_detail, name='hotel_detail'),
    path('book/<int:room_id>/', views.book_room, name='book_room'), # ოთახის დაჯავშნა
    path('my-bookings/', views.booked_rooms, name='booked_rooms'), # ჯავშნების სია
    path('cancel-booking/<int:booking_id>/', views.cancel_booking, name='cancel_booking'), # გაუქმება
    path('rooms/', views.rooms_list, name='rooms_list'), # ყველა ნომრის გვერდი
]