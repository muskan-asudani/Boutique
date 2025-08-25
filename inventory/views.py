from django.shortcuts import render
from django.http import JsonResponse, Http404
from .models import Dress, Rental
from django.shortcuts import get_object_or_404



# Create your views here.
def check_availability(request, dress_id):
    start_date=request.GET.get('start_date')
    return_date=request.GET.get('return_date')


    if not start_date or not return_date:
        return JsonResponse({'error': 'Start date and return date are required.'}, status=400)
    
    dress=get_object_or_404(Dress, pk=dress_id)

    if dress.status != "available":
        return JsonResponse({
            "available": False,
            "reason": f"Dress is currently unavailable due to {dress.get_status_display()}"
        })

    conflicting_rentals=Rental.objects.filter(
        dress_id=dress,
        start_date__lte=start_date,
        return_date__gte=return_date,
    )

    if conflicting_rentals.exists():
        return JsonResponse({"available": False, "message": "Dress is already booked for these dates."})
    else:
        return JsonResponse({"available": True, "message": "Dress is available!"})
  
    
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
    
def dress_rental_history(request, dress_id):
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

    return JsonResponse(data)