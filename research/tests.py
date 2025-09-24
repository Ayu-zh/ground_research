from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from django.core.exceptions import ValidationError
from datetime import date, timedelta
from .models import ResearchCategory, ResearchEntry


class ResearchCategoryModelTest(TestCase):
    def test_category_creation(self):
        """Test creating a research category."""
        category = ResearchCategory.objects.create(
            name="Wildlife Observation",
            description="Observations of local wildlife"
        )
        self.assertEqual(category.name, "Wildlife Observation")
        self.assertTrue(category.is_active)
        self.assertIsNotNone(category.created_at)

    def test_category_str_representation(self):
        """Test string representation of category."""
        category = ResearchCategory.objects.create(name="Plant Species")
        self.assertEqual(str(category), "Plant Species")


class ResearchEntryModelTest(TestCase):
    def setUp(self):
        """Set up test data."""
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.category = ResearchCategory.objects.create(
            name="Test Category",
            description="Test description"
        )

    def test_entry_creation(self):
        """Test creating a research entry."""
        entry = ResearchEntry.objects.create(
            researcher=self.user,
            category=self.category,
            location="Test Location",
            latitude=40.7128,
            longitude=-74.0060,
            notes="This is a test research entry with sufficient length.",
            date_collected=date.today()
        )
        self.assertEqual(entry.researcher, self.user)
        self.assertEqual(entry.category, self.category)
        self.assertEqual(entry.location, "Test Location")
        self.assertIsNotNone(entry.created_at)

    def test_entry_validation_short_notes(self):
        """Test validation for short notes."""
        entry = ResearchEntry(
            researcher=self.user,
            category=self.category,
            location="Test Location",
            notes="Short",  # Too short
            date_collected=date.today()
        )
        with self.assertRaises(ValidationError):
            entry.full_clean()

    def test_entry_validation_future_date(self):
        """Test validation for future collection date."""
        future_date = date.today() + timedelta(days=1)
        entry = ResearchEntry(
            researcher=self.user,
            category=self.category,
            location="Test Location",
            notes="This is a valid research entry with sufficient length.",
            date_collected=future_date
        )
        with self.assertRaises(ValidationError):
            entry.full_clean()

    def test_entry_validation_gps_coordinates(self):
        """Test validation for GPS coordinates."""
        # Test with only latitude
        entry = ResearchEntry(
            researcher=self.user,
            category=self.category,
            location="Test Location",
            latitude=40.7128,  # Only latitude provided
            notes="This is a valid research entry with sufficient length.",
            date_collected=date.today()
        )
        with self.assertRaises(ValidationError):
            entry.full_clean()

    def test_entry_str_representation(self):
        """Test string representation of entry."""
        entry = ResearchEntry.objects.create(
            researcher=self.user,
            category=self.category,
            location="Central Park",
            notes="This is a test research entry with sufficient length.",
            date_collected=date.today()
        )
        expected_str = f"Central Park - {self.category} ({date.today()})"
        self.assertEqual(str(entry), expected_str)


class ResearchViewsTest(TestCase):
    def setUp(self):
        """Set up test data."""
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.admin_user = User.objects.create_user(
            username='admin',
            email='admin@example.com',
            password='adminpass123',
            is_staff=True
        )
        self.category = ResearchCategory.objects.create(
            name="Test Category"
        )

    def test_login_required_for_entry_list(self):
        """Test that login is required for entry list."""
        response = self.client.get(reverse('entry_list'))
        self.assertRedirects(response, '/login/?next=/')

    def test_entry_list_view_authenticated(self):
        """Test entry list view for authenticated user."""
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(reverse('entry_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'My Research Entries')

    def test_signup_view(self):
        """Test signup view."""
        response = self.client.get(reverse('signup'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Create Researcher Account')

    def test_admin_dashboard_requires_staff(self):
        """Test that admin dashboard requires staff privileges."""
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(reverse('admin_dashboard'))
        # Should redirect or return 403
        self.assertNotEqual(response.status_code, 200)

    def test_admin_dashboard_for_staff(self):
        """Test admin dashboard for staff user."""
        self.client.login(username='admin', password='adminpass123')
        response = self.client.get(reverse('admin_dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Admin Dashboard')


class ResearchFormsTest(TestCase):
    def setUp(self):
        """Set up test data."""
        self.category = ResearchCategory.objects.create(name="Test Category")

    def test_research_entry_form_valid_data(self):
        """Test research entry form with valid data."""
        from .forms import ResearchEntryForm
        
        form_data = {
            'category': self.category.id,
            'location': 'Test Location',
            'latitude': 40.7128,
            'longitude': -74.0060,
            'notes': 'This is a valid research entry with sufficient length.',
            'date_collected': date.today()
        }
        form = ResearchEntryForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_research_entry_form_invalid_notes(self):
        """Test research entry form with invalid notes."""
        from .forms import ResearchEntryForm
        
        form_data = {
            'category': self.category.id,
            'location': 'Test Location',
            'notes': 'Short',  # Too short
            'date_collected': date.today()
        }
        form = ResearchEntryForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('notes', form.errors)

    def test_research_entry_form_mismatched_coordinates(self):
        """Test research entry form with mismatched GPS coordinates."""
        from .forms import ResearchEntryForm
        
        form_data = {
            'category': self.category.id,
            'location': 'Test Location',
            'latitude': 40.7128,  # Only latitude provided
            'notes': 'This is a valid research entry with sufficient length.',
            'date_collected': date.today()
        }
        form = ResearchEntryForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('__all__', form.errors)
