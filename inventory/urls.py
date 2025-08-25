from django.urls import path
from . import views

urlpatterns=[
    path('check_availability/<int:dress_id>/',
         views.check_availability,
         name='check_availability'
         ),
    path("dress/<int:dress_id>/set_washing/",views.set_dress_washing, name="set_dress_washing"),
    path("dress/<int:dress_id>/set_available/", views.set_dress_available, name="set_dress_available"),
    path("api/dress/<int:dress_id>/history/", views.dress_rental_history, name="dress_history"),
]