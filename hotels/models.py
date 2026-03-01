from django.db import models    # მოდელის შექმნა
from django.core.validators import MinValueValidator #მონაცემების ვალიდაციისთვის

# სასტუმროს მოდელი
class Hotel(models.Model):
    name = models.CharField(max_length=100)
    city = models.CharField(max_length=100, default="თბილისი")
    address = models.CharField(max_length=100)
    description = models.TextField()
    pictures = models.URLField(blank=True, help_text="სასტუმროს მთავარი ფოტოს ლინკი")  # blank=True-ს გამო შევძლებთ სურათის ლინკის გარეშეც სასტუმროს დამატებას
    
    def __str__(self):
        return self.name

# ოთახის მოდელი
class Room(models.Model):
    hotel = models.ForeignKey(Hotel, on_delete=models.CASCADE, related_name='rooms') # კავშირი სასტუმროსთან, თუ სასტუმრო წაიშლება, მისი ოთახებიც წაიშლება, related_name='rooms' სასტუმროებიდან ვწვდებით მის ოთახებს
    name = models.CharField(max_length=100)
    price_per_night = models.DecimalField(max_digits=8, decimal_places=2)
    maximum_guests = models.IntegerField(validators=[MinValueValidator(1)])   # ვალიდაცია, რომ სტუმრების რაოდენობა 1-ზე ნაკლები არ იყოს
    picture = models.URLField(blank=True)
    description = models.TextField(blank=True)
    available = models.BooleanField(default=True)
    is_favorite = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.name} ({self.hotel.name})"

# ჯავშნის მოდელი
class Booking(models.Model):
    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name='bookings')  # კავშირი ოთახთან, თუ ოთახი წაიშლება, მისი ჯავშნებიც წაიშლება, related_name='bookings' ოთახებიდან ვწვდებით მის ჯავშნებს
    customer_name = models.CharField(max_length=100)
    customer_phone = models.CharField(max_length=20)
    check_in = models.DateField()
    check_out = models.DateField()
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.customer_name} - {self.room.name} ({self.check_in})"
    
    class Meta:
        ordering = ['-created_at']  # სორტირება: ბოლო ჯავშნები გამოჩნდეს სიის თავში