from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib import messages
from django.views.generic import ListView, DetailView, CreateView, UpdateView
from django.urls import reverse_lazy
from django.db.models import Q, Count
from django.db.models.functions import TruncMonth
from django.http import JsonResponse, HttpResponse
from django.core.paginator import Paginator
import csv
from datetime import datetime

from .models import ResearchEntry, ResearchCategory
from .forms import ResearcherSignupForm, ResearchEntryForm, EntryFilterForm


def signup_view(request):
    """View for researcher registration."""
    if request.method == 'POST':
        form = ResearcherSignupForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Account created successfully! Welcome to the Ground Research Platform.')
            return redirect('entry_list')
    else:
        form = ResearcherSignupForm()
    return render(request, 'registration/signup.html', {'form': form})


class EntryListView(LoginRequiredMixin, ListView):
    """View for listing researcher's own entries."""
    model = ResearchEntry
    template_name = 'research/entry_list.html'
    context_object_name = 'entries'
    paginate_by = 10

    def get_queryset(self):
        return ResearchEntry.objects.filter(researcher=self.request.user).select_related('category')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['total_entries'] = self.get_queryset().count()
        return context


class EntryDetailView(LoginRequiredMixin, DetailView):
    """View for displaying individual entry details."""
    model = ResearchEntry
    template_name = 'research/entry_detail.html'
    context_object_name = 'entry'

    def get_queryset(self):
        # Researchers can only view their own entries
        return ResearchEntry.objects.filter(researcher=self.request.user)


class EntryCreateView(LoginRequiredMixin, CreateView):
    """View for creating new research entries."""
    model = ResearchEntry
    form_class = ResearchEntryForm
    template_name = 'research/entry_form.html'
    success_url = reverse_lazy('entry_list')

    def form_valid(self, form):
        form.instance.researcher = self.request.user
        messages.success(self.request, 'Research entry created successfully!')
        return super().form_valid(form)


class EntryUpdateView(LoginRequiredMixin, UpdateView):
    """View for updating existing research entries."""
    model = ResearchEntry
    form_class = ResearchEntryForm
    template_name = 'research/entry_form.html'
    success_url = reverse_lazy('entry_list')

    def get_queryset(self):
        # Researchers can only edit their own entries
        return ResearchEntry.objects.filter(researcher=self.request.user)

    def form_valid(self, form):
        messages.success(self.request, 'Research entry updated successfully!')
        return super().form_valid(form)


# Admin Views
def is_staff_user(user):
    """Check if user is staff/admin."""
    return user.is_staff


class AdminEntryListView(LoginRequiredMixin, UserPassesTestMixin, ListView):
    """Admin view for listing all research entries with filtering."""
    model = ResearchEntry
    template_name = 'research/admin_entry_list.html'
    context_object_name = 'entries'
    paginate_by = 20

    def test_func(self):
        return self.request.user.is_staff

    def get_queryset(self):
        queryset = ResearchEntry.objects.select_related('researcher', 'category')
        
        # Apply filters
        form = EntryFilterForm(self.request.GET)
        if form.is_valid():
            if form.cleaned_data['category']:
                queryset = queryset.filter(category=form.cleaned_data['category'])
            if form.cleaned_data['date_from']:
                queryset = queryset.filter(date_collected__gte=form.cleaned_data['date_from'])
            if form.cleaned_data['date_to']:
                queryset = queryset.filter(date_collected__lte=form.cleaned_data['date_to'])
            if form.cleaned_data['researcher']:
                queryset = queryset.filter(researcher=form.cleaned_data['researcher'])
        
        return queryset.order_by('-created_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['filter_form'] = EntryFilterForm(self.request.GET)
        context['total_entries'] = self.get_queryset().count()
        return context


@login_required
@user_passes_test(is_staff_user)
def admin_dashboard_view(request):
    """Admin dashboard with analytics."""
    # Get basic statistics
    total_entries = ResearchEntry.objects.count()
    total_researchers = ResearchEntry.objects.values('researcher').distinct().count()
    total_categories = ResearchCategory.objects.filter(is_active=True).count()
    
    # Get data for charts
    category_data = list(ResearchCategory.objects.filter(
        is_active=True,
        researchentry__isnull=False
    ).annotate(
        entry_count=Count('researchentry')
    ).values('name', 'entry_count'))
    
    # Get monthly data for trends (last 12 months)
    monthly_data = list(ResearchEntry.objects.filter(
        created_at__gte=datetime.now().replace(month=1, day=1)
    ).annotate(
        month=TruncMonth('created_at')
    ).values('month').annotate(
        count=Count('id')
    ).order_by('month'))
    
    # Get researcher contribution data
    researcher_data = list(ResearchEntry.objects.values(
        'researcher__username'
    ).annotate(
        entry_count=Count('id')
    ).order_by('-entry_count')[:10])  # Top 10 contributors
    
    context = {
        'total_entries': total_entries,
        'total_researchers': total_researchers,
        'total_categories': total_categories,
        'category_data': category_data,
        'monthly_data': monthly_data,
        'researcher_data': researcher_data,
    }
    
    return render(request, 'research/admin_dashboard.html', context)


@login_required
@user_passes_test(is_staff_user)
def export_entries_csv(request):
    """Export research entries to CSV."""
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="research_entries.csv"'
    
    writer = csv.writer(response)
    writer.writerow([
        'ID', 'Researcher', 'Category', 'Location', 'Latitude', 'Longitude',
        'Notes', 'Date Collected', 'Created At', 'Has Photo'
    ])
    
    # Apply same filters as the list view
    queryset = ResearchEntry.objects.select_related('researcher', 'category')
    form = EntryFilterForm(request.GET)
    if form.is_valid():
        if form.cleaned_data['category']:
            queryset = queryset.filter(category=form.cleaned_data['category'])
        if form.cleaned_data['date_from']:
            queryset = queryset.filter(date_collected__gte=form.cleaned_data['date_from'])
        if form.cleaned_data['date_to']:
            queryset = queryset.filter(date_collected__lte=form.cleaned_data['date_to'])
        if form.cleaned_data['researcher']:
            queryset = queryset.filter(researcher=form.cleaned_data['researcher'])
    
    for entry in queryset:
        writer.writerow([
            entry.id,
            entry.researcher.get_full_name() or entry.researcher.username,
            entry.category.name if entry.category else 'N/A',
            entry.location,
            entry.latitude or '',
            entry.longitude or '',
            entry.notes,
            entry.date_collected,
            entry.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            'Yes' if entry.photo else 'No'
        ])
    
    return response
