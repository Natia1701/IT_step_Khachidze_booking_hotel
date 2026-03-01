from django.core.management.base import BaseCommand
from hotels.models import Room, Hotel
import csv

class Command(BaseCommand):
    help = 'Import rooms from CSV file'

    def handle(self, *args, **kwargs):
        csv_path = 'rooms.csv'
        with open(csv_path, newline='', encoding='utf-8') as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                hotel = Hotel.objects.get(id=row['hotel_id'])
                Room.objects.create(
                    hotel=hotel,
                    name=row['name'],
                    price_per_night=row['price_per_night'],
                    picture=row['picture'],
                    description=row['description'],
                    maximum_guests=row['maximum_guests']
                )
        self.stdout.write(self.style.SUCCESS('Rooms imported from CSV!'))