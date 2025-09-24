from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import ResearchEntry, ResearchCategory
from datetime import date


class ResearcherSignupForm(UserCreationForm):
    """Custom signup form for researchers."""
    email = forms.EmailField(required=True, help_text="Required. Enter a valid email address.")
    first_name = forms.CharField(max_length=30, required=True, help_text="Required.")
    last_name = forms.CharField(max_length=30, required=True, help_text="Required.")

    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'email', 'password1', 'password2')

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        if commit:
            user.save()
        return user


class ResearchEntryForm(forms.ModelForm):
    """Form for creating and editing research entries."""
    
    class Meta:
        model = ResearchEntry
        fields = ['category', 'location', 'latitude', 'longitude', 'notes', 'photo', 'date_collected']
        widgets = {
            'location': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter location description'
            }),
            'latitude': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., 40.7128',
                'step': 'any'
            }),
            'longitude': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., -74.0060',
                'step': 'any'
            }),
            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Enter detailed research notes (minimum 10 characters)'
            }),
            'photo': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*'
            }),
            'date_collected': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
                'max': date.today().isoformat()
            }),
            'category': forms.Select(attrs={
                'class': 'form-control'
            })
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Only show active categories
        self.fields['category'].queryset = ResearchCategory.objects.filter(is_active=True)
        
    def clean_notes(self):
        notes = self.cleaned_data.get('notes')
        if notes and len(notes.strip()) < 10:
            raise forms.ValidationError('Notes must be at least 10 characters long.')
        return notes

    def clean_date_collected(self):
        date_collected = self.cleaned_data.get('date_collected')
        if date_collected and date_collected > date.today():
            raise forms.ValidationError('Collection date cannot be in the future.')
        return date_collected

    def clean(self):
        cleaned_data = super().clean()
        latitude = cleaned_data.get('latitude')
        longitude = cleaned_data.get('longitude')
        
        # Validate GPS coordinates are both provided or both empty
        if (latitude is None) != (longitude is None):
            raise forms.ValidationError('Both latitude and longitude must be provided together, or both left empty.')
        
        return cleaned_data


class EntryFilterForm(forms.Form):
    """Form for filtering research entries."""
    category = forms.ModelChoiceField(
        queryset=ResearchCategory.objects.filter(is_active=True),
        required=False,
        empty_label="All Categories",
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    date_from = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date'
        })
    )
    date_to = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date'
        })
    )
    researcher = forms.ModelChoiceField(
        queryset=User.objects.filter(research_entries__isnull=False).distinct(),
        required=False,
        empty_label="All Researchers",
        widget=forms.Select(attrs={'class': 'form-control'})
    )