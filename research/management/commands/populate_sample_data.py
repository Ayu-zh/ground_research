from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from research.models import ResearchCategory, ResearchEntry
from datetime import date, timedelta
import random


class Command(BaseCommand):
    help = 'Populate the database with sample research data'

    def handle(self, *args, **options):
        self.stdout.write('Creating sample data...')
        
        # Create research categories
        categories_data = [
            ('Wildlife Observation', 'Observations of local wildlife and their behavior'),
            ('Plant Species', 'Documentation of plant species and their characteristics'),
            ('Water Quality', 'Water quality measurements and analysis'),
            ('Soil Analysis', 'Soil composition and quality studies'),
            ('Weather Patterns', 'Meteorological observations and data'),
            ('Geological Survey', 'Rock formations and geological features'),
            ('Ecosystem Health', 'Overall ecosystem condition assessments'),
        ]
        
        categories = []
        for name, description in categories_data:
            category, created = ResearchCategory.objects.get_or_create(
                name=name,
                defaults={'description': description}
            )
            categories.append(category)
            if created:
                self.stdout.write(f'Created category: {name}')
        
        # Create sample researchers
        researchers_data = [
            ('researcher1', 'John', 'Doe', 'john.doe@example.com'),
            ('researcher2', 'Jane', 'Smith', 'jane.smith@example.com'),
            ('researcher3', 'Mike', 'Johnson', 'mike.johnson@example.com'),
        ]
        
        researchers = []
        for username, first_name, last_name, email in researchers_data:
            user, created = User.objects.get_or_create(
                username=username,
                defaults={
                    'first_name': first_name,
                    'last_name': last_name,
                    'email': email,
                }
            )
            if created:
                user.set_password('password123')
                user.save()
                self.stdout.write(f'Created researcher: {username}')
            researchers.append(user)
        
        # Create sample research entries
        sample_entries = [
            {
                'location': 'Central Park, New York',
                'latitude': 40.7829,
                'longitude': -73.9654,
                'notes': 'Observed a family of red-tailed hawks nesting in the oak trees near the reservoir. The adult birds were actively hunting and bringing food back to the nest. Weather conditions were clear with light winds.',
                'category': 'Wildlife Observation',
            },
            {
                'location': 'Yellowstone National Park, Wyoming',
                'latitude': 44.4280,
                'longitude': -110.5885,
                'notes': 'Documented several species of wildflowers blooming in the alpine meadows. Notable species include Indian paintbrush, lupine, and mountain aster. Soil appeared well-drained with high organic content.',
                'category': 'Plant Species',
            },
            {
                'location': 'Lake Tahoe, California',
                'latitude': 39.0968,
                'longitude': -120.0324,
                'notes': 'Water quality testing revealed pH levels of 7.2, dissolved oxygen at 8.5 mg/L, and temperature of 18°C. Water clarity was excellent with visibility extending to 20 feet depth.',
                'category': 'Water Quality',
            },
            {
                'location': 'Grand Canyon, Arizona',
                'latitude': 36.1069,
                'longitude': -112.1129,
                'notes': 'Geological survey of the South Rim revealed distinct sedimentary layers dating back millions of years. Limestone and sandstone formations were particularly well-preserved.',
                'category': 'Geological Survey',
            },
            {
                'location': 'Everglades National Park, Florida',
                'latitude': 25.2866,
                'longitude': -80.8987,
                'notes': 'Ecosystem health assessment shows good biodiversity with healthy populations of wading birds, alligators, and fish species. Water levels appear normal for the season.',
                'category': 'Ecosystem Health',
            },
        ]
        
        for i, entry_data in enumerate(sample_entries):
            category = ResearchCategory.objects.get(name=entry_data['category'])
            researcher = researchers[i % len(researchers)]
            
            # Random date within the last 30 days
            days_ago = random.randint(1, 30)
            collection_date = date.today() - timedelta(days=days_ago)
            
            entry, created = ResearchEntry.objects.get_or_create(
                location=entry_data['location'],
                researcher=researcher,
                defaults={
                    'category': category,
                    'latitude': entry_data.get('latitude'),
                    'longitude': entry_data.get('longitude'),
                    'notes': entry_data['notes'],
                    'date_collected': collection_date,
                }
            )
            
            if created:
                self.stdout.write(f'Created entry: {entry_data["location"]}')
        
        self.stdout.write(
            self.style.SUCCESS(
                f'Successfully created sample data:\n'
                f'- {len(categories)} categories\n'
                f'- {len(researchers)} researchers\n'
                f'- {len(sample_entries)} research entries'
            )
        )