from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'dresses', views.DressViewSet)
router.register(r'categories', views.CategoryViewSet)
router.register(r'stores', views.StoreViewSet)
router.register(r'rentals', views.RentalViewSet)

urlpatterns = [
    path("dress/<int:dress_id>/set_washing/",views.set_dress_washing, name="set_dress_washing"),
    path("dress/<int:dress_id>/set_available/", views.set_dress_available, name="set_dress_available"),
    #path("dress/<int:dress_id>/dress_rental_history/", views.dress_rental_history, name="dress_history")
    path('api/', include(router.urls)),
]