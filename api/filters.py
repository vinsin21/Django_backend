from django.db.models import Q
from django_filters import rest_framework as filters
from .models import Job


class JobFilter(filters.FilterSet):
    # This creates a 'search' query parameter that searches the 'title' and 'skills' fields.
    # 'icontains' is a case-insensitive search, equivalent to your regex with the 'i' option.
    search = filters.CharFilter(
        method='filter_by_search', label="Search in title and skills")

    # 'location' will also be a case-insensitive search
    location = filters.CharFilter(lookup_expr='icontains')

    class Meta:
        model = Job
        # Define the exact fields we can filter on.
        fields = ['location', 'experienceLevel', 'jobType', 'sourcePlatform']

    def filter_by_search(self, queryset, name, value):
        # This logic performs an OR search between the two fields.
        return queryset.filter(
            Q(title__icontains=value) | Q(skills__icontains=value)
        )
