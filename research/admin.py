from django.contrib import admin
from .models import ResearchCategory, ResearchEntry


@admin.register(ResearchCategory)
class ResearchCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'description']
    list_editable = ['is_active']


@admin.register(ResearchEntry)
class ResearchEntryAdmin(admin.ModelAdmin):
    list_display = ['location', 'category', 'researcher', 'date_collected', 'created_at']
    list_filter = ['category', 'date_collected', 'created_at']
    search_fields = ['location', 'notes', 'researcher__username']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'date_collected'
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('researcher', 'category', 'location', 'date_collected')
        }),
        ('GPS Coordinates', {
            'fields': ('latitude', 'longitude'),
            'classes': ('collapse',)
        }),
        ('Content', {
            'fields': ('notes', 'photo')
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
