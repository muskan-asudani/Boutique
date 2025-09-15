from django.shortcuts import render
from django.http import JsonResponse, Http404
from .models import Dress, Rental
from django.shortcuts import get_object_or_404
from rest_framework import viewsets
from rest_framework.permissions import IsAdminUser, AllowAny, IsAuthenticated
from .models import Dress, Category, Store, Rental
from .serializers import (
    DressSerializer, 
    CategorySerializer, 
    StoreSerializer, 
    RentalSerializer
)
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from .filters import DressFilter
from django.utils import timezone
from datetime import date 

# Create your views here.
# def check_availability(request, dress_id):
#     start_date=request.GET.get('start_date')
#     return_date=request.GET.get('return_date')


#     if not start_date or not return_date:
#         return JsonResponse({'error': 'Start date and return date are required.'}, status=400)
    
#     dress=get_object_or_404(Dress, pk=dress_id)

#     if dress.status != "available":
#         return JsonResponse({
#             "available": False,
#             "reason": f"Dress is currently unavailable due to {dress.get_status_display()}"
#         })

#     conflicting_rentals=Rental.objects.filter(
#         dress_id=dress,
#         start_date__lte=start_date,
#         return_date__gte=return_date,
#     )

#     if conflicting_rentals.exists():
#         return JsonResponse({"available": False, "message": "Dress is already booked for these dates."})
#     else:
#         return JsonResponse({"available": True, "message": "Dress is available!"})
  
    
def set_dress_washing(request, dress_id):
    try:
        dress = Dress.objects.get(pk=dress_id)
        dress.status = "washing"
        dress.save()
        return JsonResponse({"message": f"Dress {dress.dress} marked as washing."})
    except Dress.DoesNotExist:
        raise Http404("Dress not found")

def set_dress_available(request, dress_id):
    try:
        dress = Dress.objects.get(pk=dress_id)
        dress.status = "available"
        dress.save()
        return JsonResponse({"message": f"Dress {dress.dress} is now available."})
    except Dress.DoesNotExist:
        raise Http404("Dress not found")
    
""" def dress_rental_history(request, dress_id):
    rentals= Rental.objects.filter(dress_id=dress_id).order_by('-start_date')

    data={
        "total_rentals": rentals.count(),
        "history":[]
    }

    for rental in rentals:
        data["history"].append({
            "renter_name": rental.renter_name,
            "start_date": rental.start_date,
            "return_date": rental.return_date,
            "is_returned": rental.is_returned,
            "deposit_returned": rental.Deposit_returned
        })

    return JsonResponse(data) """

class DressViewSet(viewsets.ModelViewSet):
    queryset = Dress.objects.all()
    serializer_class = DressSerializer
    permission_classes = [IsAdminUser]
    filterset_class= DressFilter
    filter_backends = [DjangoFilterBackend]

    @action(detail=True, methods=['get'])
    def check_availability(self, request, pk=None):
        start_date = request.query_params.get('start_date')
        return_date = request.query_params.get('return_date')
        dress = self.get_object()
        
        overlapping = Rental.objects.filter(
            dress_id=dress,
            start_date__lt=return_date,
            return_date__gt=start_date
        )
        
        is_available = not overlapping.exists()
        return Response({
            'is_available': is_available,
            'message': 'Dress is available' if is_available else 'Dress is not available for these dates'
        })

    """ @action(detail=True, methods=['get'])
    def history(self, request, pk=None):
        dress = self.get_object()
        rentals = Rental.objects.filter(
            dress_id=dress
        ).order_by('-start_date')  # Most recent first
        
        serializer = RentalSerializer(rentals, many=True)
        return Response(serializer.data) """
    
    @action(detail=True, methods=['get'])
    def history(self, request, pk=None):
        dress = self.get_object()
        rentals = Rental.objects.filter(dress_id=dress).order_by('-start_date')
        
        history = [
            {
                "renter_name": rental.renter_name,
                "start_date": rental.start_date,
                "return_date": rental.return_date,
                "is_returned": rental.is_returned,
                "Deposit_returned": rental.Deposit_returned  
            } for rental in rentals
        ]
        return Response({
            "total_rentals": rentals.count(),
            "history": history
        })

class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAdminUser]

class StoreViewSet(viewsets.ModelViewSet):
    queryset = Store.objects.all()
    serializer_class = StoreSerializer
    permission_classes = [IsAdminUser]

class RentalViewSet(viewsets.ModelViewSet):
    queryset = Rental.objects.all()
    serializer_class = RentalSerializer
    permission_classes = [IsAdminUser]

    @action(detail=False, methods=['get'])
    def pending_returns(self, request):
        """Rentals that are due today and overdue"""
        today =date.today()

        due_today= Rental.objects.filter(
            return_date=today,
            dress_id_status='rented'
        )

        overdue= Rental.objects.filter(
            return_date__lt=today,
            dress_id_status='rented'
        )

        response_data= {
            'due_today': RentalSerializer(due_today, many=True).data,
            'overdue': RentalSerializer(overdue, many= True).data
        }
        return Response(response_data)