from django_filters import rest_framework as filters
from .models import Dress
from django.db.models import Q

class DressFilter(filters.FilterSet):
    start_date = filters.DateFilter(method='filter_availability')
    return_date = filters.DateFilter(method='filter_availability')

    def filter_availability(self, queryset, name, value):
        start = self.data.get('start_date')
        end = self.data.get('return_date')
        
        if start and end:
            return queryset.exclude(
                rental__start_date__lt=end,
                rental__return_date__gt=start,
                rental__dress__status='rented'
            ).filter(status='available')
        return queryset
    
    class Meta:
        model = Dress
        fields = {
            'status': ['exact'],
            'category': ['exact'],
        }