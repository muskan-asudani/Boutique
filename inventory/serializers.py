

from rest_framework import serializers
from .models import Dress, Category, Store, Rental
from datetime import date

class DressSerializer(serializers.ModelSerializer):
    class Meta:
        model = Dress
        fields = ['dress', 'description', 'image', 'price', 'category']

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['cat_id', 'name']

class StoreSerializer(serializers.ModelSerializer):
    class Meta:
        model = Store
        fields = ['name', 'address']

class RentalSerializer(serializers.ModelSerializer):
    dress_name = serializers.CharField(source='dress_id.dress')
    customer_phone = serializers.CharField(source='renter_phone')
    days_overdue = serializers.SerializerMethodField()

    class Meta:
        model = Rental
        fields = ['id', 'dress_name', 'customer_phone', 'start_date', 
                 'return_date', 'days_overdue']

    def get_days_overdue(self, obj):
        if obj.return_date < date.today():
            return (date.today() - obj.return_date).days
        return 0
    
        