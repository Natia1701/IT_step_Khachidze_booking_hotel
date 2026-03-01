from django.core.management.base import BaseCommand
from hotels.models import Hotel
import requests
# თუ ლინკი იმუშავებს, მაშინ ამ კოდით ჩაიტვირთება სასტუმროები.
# class Command(BaseCommand):
#     help = 'Import hotels from external API'

#     def handle(self, *args, **kwargs):
#         # სწორი URL Swagger-იდან
#         url = 'https://hotelbooking.stepprojects.ge/api/Hotels/GetHotels'
        
#         try:
#             response = requests.get(url)
#             response.raise_for_status() # ამოწმებს, კავშირი შედგა თუ არა
#             hotels_data = response.json()

#             for hotel in hotels_data:
#                 # ვიყენებთ update_or_create-ს, რომ დუბლიკატები არ შეიქმნას
#                 obj, created = Hotel.objects.update_or_create(
#                     name=hotel['name'],
#                     defaults={
#                         'address': hotel.get('address', 'მისამართი არაა'), # Swagger-ში არის 'address'
#                         'city': hotel['city'],
#                         'image': hotel['featuredImage']
#                     }
#                 )
#                 if created:
#                     self.stdout.write(self.style.SUCCESS(f"დაემატა: {hotel['name']}"))
#                 else:
#                     self.stdout.write(self.style.WARNING(f"განახლდა: {hotel['name']}"))

#         except Exception as e:
#             self.stdout.write(self.style.ERROR(f'შეცდომა: {e}'))
# თუ ლინკი იმუშავებს, მაშინ ამ კოდით ჩაიტვირთება სასტუმროები.


# csv ფაილიდან სასტუ,როების ჩატვირთვა და შენახვა ბაზაში
import csv
class Command(BaseCommand):
    help = 'Import hotels from CSV file'

    def handle(self, *args, **kwargs):
        csv_path = 'hotels.csv' 
        with open(csv_path, newline='', encoding='utf-8') as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                Hotel.objects.create(
        name = row['name'],
        address = row['location'], 
        city = row['city'],
        description = row['description'],
        pictures = row['image'] 
        )
        self.stdout.write(self.style.SUCCESS('Hotels imported from CSV!'))