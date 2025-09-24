from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from django.core.exceptions import ValidationError


def validate_latitude(value):
    """Validate latitude is between -90 and 90 degrees."""
    if value < -90 or value > 90:
        raise ValidationError('Latitude must be between -90 and 90 degrees.')


def validate_longitude(value):
    """Validate longitude is between -180 and 180 degrees."""
    if value < -180 or value > 180:
        raise ValidationError('Longitude must be between -180 and 180 degrees.')


class ResearchCategory(models.Model):
    """Model for research categories."""
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name_plural = "Research Categories"
        ordering = ['name']

    def __str__(self):
        return self.name


class ResearchEntry(models.Model):
    """Model for research entries submitted by researchers."""
    researcher = models.ForeignKey(User, on_delete=models.CASCADE, related_name='research_entries')
    category = models.ForeignKey(ResearchCategory, on_delete=models.SET_NULL, null=True, blank=True)
    location = models.CharField(max_length=200)
    latitude = models.FloatField(
        null=True, 
        blank=True, 
        validators=[validate_latitude],
        help_text="Latitude in decimal degrees (-90 to 90)"
    )
    longitude = models.FloatField(
        null=True, 
        blank=True, 
        validators=[validate_longitude],
        help_text="Longitude in decimal degrees (-180 to 180)"
    )
    notes = models.TextField(help_text="Detailed research notes (minimum 10 characters)")
    photo = models.ImageField(
        upload_to="research_photos/", 
        null=True, 
        blank=True,
        help_text="Optional photo (JPEG, PNG, WebP, max 10MB)"
    )
    date_collected = models.DateField(help_text="Date when the research data was collected")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = "Research Entries"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['category', 'date_collected']),
            models.Index(fields=['researcher', 'created_at']),
            models.Index(fields=['date_collected']),
        ]

    def __str__(self):
        return f"{self.location} - {self.category} ({self.date_collected})"

    def clean(self):
        """Custom validation for the model."""
        super().clean()
        
        # Validate notes minimum length
        if self.notes and len(self.notes.strip()) < 10:
            raise ValidationError({'notes': 'Notes must be at least 10 characters long.'})
        
        # Validate date_collected is not in the future
        from datetime import date
        if self.date_collected and self.date_collected > date.today():
            raise ValidationError({'date_collected': 'Collection date cannot be in the future.'})
        
        # Validate GPS coordinates are both provided or both empty
        if (self.latitude is None) != (self.longitude is None):
            raise ValidationError('Both latitude and longitude must be provided together, or both left empty.')
