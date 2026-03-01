from django.db.models import Q   # Q ობიექტი  გვაძლევს ფილტრაციის საშუალებას
from django.shortcuts import render, get_object_or_404, redirect   # ვხმარობთ get_object_or_404 ფუნქციას, რომელიც ან გვიბრუნებს ობიექტს, ან 404 შეცდომას redirect ფუნქციას ვხმარობთ გვერდის გადამისამართებისთვის render ფუნქციას ვხმარობთ გვერდის ასახვისთვის(HTML+python)
from django.contrib import messages
from .models import Hotel, Room, Booking
from datetime import datetime, date, timedelta

# ყველა ნომრის გვერდი ფილტრაციით
def rooms_list(request):
    rooms = Room.objects.all()

    # ფილტრის პარამეტრები
    room_type = request.GET.get('type')
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')

    check_in = request.GET.get('check_in')
    check_out = request.GET.get('check_out')
    today = date.today()
    tomorrow = today + timedelta(days=1)   # თუ არ არის მითითებული check_out, დავაყენოთ ნაგულისხმევად ხვალის თარიღი

    # თუ არ არის მითითებული თარიღები, ჩავსვათ ნაგულისხმევად
    if not check_in:
        check_in = today.strftime('%Y-%m-%d')
    if not check_out:
        check_out = tomorrow.strftime('%Y-%m-%d')

    # ოთახის ტიპის მიხედვით ფილტრი
    # თუ მომხმარებელმა აირჩია ტიპი, ვფილტრავთ ოთახებს დასახელების მიხედვით (დიდი და პატარა ასოების გარჩევის გარეშე)
    if room_type:
        rooms = rooms.filter(name__icontains=room_type)

    # ფასის მიხედვით ფილტრი
    if min_price:
        rooms = rooms.filter(price_per_night__gte=min_price)
    if max_price:
        rooms = rooms.filter(price_per_night__lte=max_price)


    # თარიღების მიხედვით ხელმისაწვდომობის ფილტრი
    # თუ ორივე თარიღი მითითებულია, ვაჩვენებთ მხოლოდ თავისუფალ ნომრებს
    if check_in and check_out:
        rooms = rooms.exclude(
            bookings__check_in__lt=check_out,
            bookings__check_out__gt=check_in
        )

    # ბაზიდან ვიღებთ ოთახების ყველა უნიკალურ სახელს (ტიპს) ფილტრის ჩამონათვალისთვის
    # თუ ბაზაში დავამატებთ ახალი ტიპის ნომერს არ მოგვიწევს html ფაილის შეცვლა, რადგან ეს ჩამონათვალი ავტომატურად აისახება
    room_types = Room.objects.values_list('name', flat=True).distinct()

    # ვამზადებთ მონაცემთა კონტექსტს, რომელსაც გადავცემთ HTML-ს
    context = {
        'rooms': rooms,
        'room_types': room_types,
        'selected_type': room_type or '',
        'min_price': min_price or '',
        'max_price': max_price or '',
        'check_in': check_in,
        'check_out': check_out,
    }

    # ვაერთიანებთ HTML ფაილს და ჩვენს მომზადებულ მონაცემებს
    return render(request, 'hotels/rooms_list.html', context)


# მთავარი გვერდი
def home(request):
    favorite_rooms = Room.objects.filter(is_favorite=True)[:10]
    return render(request, 'hotels/home.html', {'favorite_rooms': favorite_rooms})


# სასტუმროების სია
def hotels_list(request):
    # ვიღებთ ქალაქის სახელს URL-იდან (თუ მომხმარებელმა აირჩია ფილტრში)
    city_query = request.GET.get('city')
    
    # თუ ქალაქი არჩეულია, ვფილტრავთ სასტუმროებს
    if city_query:
        hotels = Hotel.objects.filter(city__icontains=city_query)
    else:
        hotels = Hotel.objects.all()
    
    # ბაზიდან მომაქვს ყველა უნიკალური ქალაქის სია ფილტრის მენიუს შესავსებად
    cities = Hotel.objects.values_list('city', flat=True).distinct()
    
    # გადავცემთ სასტუმროებს და ქალაქების სიას HTML-ს
    return render(request, 'hotels/hotel_list.html', {
        'hotels': hotels,
        'cities': cities
    })


# კონკრეტული სასტუმროს გვერდი ოთახების ფილტრაციით
def hotel_detail(request, hotel_id):
    # ვპოულობთ სასტუმროს ID-ით, თუ არ არსებობს - ვაბრუნებთ 404 შეცდომას
    hotel = get_object_or_404(Hotel, id=hotel_id)
    
    # ვიღებთ ამ სასტუმროს ყველა ოთახს 
    rooms = hotel.rooms.all()

    # URL-იდან წამოვიღებთ ფილტრაციის ყველა პარამეტრს
    check_in = request.GET.get('check_in')
    check_out = request.GET.get('check_out')
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')
    guests = request.GET.get('guests')
    room_id = request.GET.get('room_id')

    # ამოვყრით (exclude) იმ ოთახებს, რომლებიც ამ დროს დაკავებულია
    # გადამოწმება აუცილებელია, რადგან მომხმარებელი შეიძლება პირდაპირ ამ გვერდზე შემოვიდეს 
    # ან სანამ ის ათვალიერებს, ოთახი სხვა მომხმარებელმა დაჯავშნოს.

    if check_in and check_out:
        rooms = rooms.exclude(
            bookings__check_in__lt=check_out,
            bookings__check_out__gt=check_in
        )

    # ვფილტრავთ ოთახებს ფასის მიხედვით 
    if min_price:
        rooms = rooms.filter(price_per_night__gte=min_price)
    if max_price:
        rooms = rooms.filter(price_per_night__lte=max_price)
        
    # ვტოვებთ მხოლოდ იმ ოთახებს, სადაც მითითებული რაოდენობის სტუმარი დაეტევა
    if guests:
        rooms = rooms.filter(maximum_guests__gte=guests)
        
    # თუ მომხმარებელი გადმოვიდა კონკრეტული ოთახის ლინკიდან, ვფილტრავთ სიას, რომ მხოლოდ ეს ოთახი გამოჩნდეს
    if room_id:
        rooms = rooms.filter(id=room_id)

    # ვაბრუნებთ სასტუმროს, ოთახებს და თარიღებს HTML-ში გამოსაჩენად
    return render(request, 'hotels/hotel_detail.html', {
        'hotel': hotel, 
        'rooms': rooms,
        'check_in': check_in,
        'check_out': check_out
    })


def book_room(request, room_id):
    # ჯავშნის გაკეთება ხდება მხოლოდ POST მოთხოვნით
    if request.method == 'POST':
        room = get_object_or_404(Room, id=room_id)
        
        # ვიღებთ მომხმარებლის მიერ შევსებულ ინფორმაციას
        name = request.POST.get('customer_name')
        phone = request.POST.get('customer_phone')
        check_in = request.POST.get('check_in')
        check_out = request.POST.get('check_out')

        # ვამოწმებთ, რომ არცერთი ველი არ არის ცარიელი
        if not all([name, phone, check_in, check_out]):
            messages.error(request, "გთხოვთ შეავსოთ ყველა ველი.")
            return redirect('hotel_detail', hotel_id=room.hotel.id)

        try:
            # ტექსტური თარიღები გადაგვყავს თარიღის ობიექტებში მათემატიკური გამოთვლებისთვის
            date_format = "%Y-%m-%d"
            d1 = datetime.strptime(check_in, date_format)
            d2 = datetime.strptime(check_out, date_format)
            today = datetime.today().date()
            days = (d2 - d1).days

            # ლოგიკური შემოწმება: თარიღი არ უნდა იყოს წარსულში და გასვლა უნდა მოხდეს ჩასვლის შემდეგ
            if d1.date() < today:
                messages.error(request, "ჩასვლის თარიღი არ შეიძლება იყოს წარსულში.")
                return redirect('hotel_detail', hotel_id=room.hotel.id)

            if days <= 0:
                messages.error(request, "გასვლის თარიღი უნდა იყოს ჩასვლის შემდეგ.")
                return redirect('hotel_detail', hotel_id=room.hotel.id)

            # გადამოწმება: ხომ არ დაასწრო სხვამ ამ ოთახის დაჯავშნა ამავე თარიღებში?
            already_booked = Booking.objects.filter(
                room=room,
                check_in__lt=check_out,
                check_out__gt=check_in
            ).exists()
            
            if already_booked:
                messages.error(request, "ეს ნომერი ამ თარიღებში უკვე დაჯავშნილია.")
                return redirect('hotel_detail', hotel_id=room.hotel.id)

            # ჯამური ფასი = ღამეების რაოდენობა * ოთახის ფასი
            total_price = days * room.price_per_night

            # ჯავშნის ჩანაწერის შექმნა ბაზაში
            try:
                Booking.objects.create(
                    room=room,
                    customer_name=name,
                    customer_phone=phone,
                    check_in=check_in,
                    check_out=check_out,
                    total_price=total_price
                )
                messages.success(request, f"ჯავშანი წარმატებით შეიქმნა! ჯამური ფასი: {total_price} ₾")
                return redirect('booked_rooms')
            except Exception:
                messages.error(request, "დაჯავშნისას დაფიქსირდა შეცდომა.")
                return redirect('hotel_detail', hotel_id=room.hotel.id)

        except ValueError:
            # თუ თარიღის ფორმატი არასწორია (მაგ: მომხმარებელმა ხელით ჩაწერა არასწორი ციფრები)
            messages.error(request, "თარიღის ფორმატი არასწორია.")
            return redirect('hotel_detail', hotel_id=room.hotel.id)

    return redirect('hotels_list')

# გაკეთებული ჯავშნების სიის ჩვენება ქალაქის მიხედვით ფილტრაციით
def booked_rooms(request):
    # ვიღებთ ქალაქის სახელს URL-იდან 
    city = request.GET.get('city')
    
    # მოგვაქვს ყველა ჯავშანი ბაზიდან
    bookings = Booking.objects.all()
    
    #  "Join" ფილტრაცია: ვფილტრავთ ჯავშნებს ოთახის, სასტუმროს, ქალაქის მიხედვით
    if city:
        # ორმაგი ქვედა ტირე (__) საშუალებას გვაძლევს გადავიდეთ დაკავშირებულ მოდელებზე
        bookings = bookings.filter(room__hotel__city=city)
    
    # ვიღებთ ქალაქების სიას ფილტრის ჩამოსაშლელი მენიუსთვის
    cities = Hotel.objects.values_list('city', flat=True).distinct()
    
    # გადავცემთ მონაცემებს HTML-ს
    return render(request, 'hotels/booked_rooms.html', {
        'bookings': bookings,
        'cities': cities,
        'selected_city': city or ''
    })


# ჯავშნის გაუქმება
def cancel_booking(request, booking_id):
    # მხოლოდ POST მეთოდით ხდება გაუქმება
    if request.method == 'POST':
        try:
            booking = get_object_or_404(Booking, id=booking_id)
            booking.delete()
            messages.success(request, "ჯავშანი წარმატებით გაუქმდა.")
        except Exception:
            messages.error(request, "ჯავშნის გაუქმება ვერ მოხერხდა.")
    return redirect('booked_rooms')