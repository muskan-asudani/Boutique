from django.db import models
from django.core.validators import RegexValidator 
from django.core.exceptions import ValidationError

# Create your models here.

class Store(models.Model):
    name=models.CharField(max_length=100,primary_key=True)
    address=models.CharField(max_length=100)

    def __str__(self):
        return self.name

class Category(models.Model):
    cat_id=models.IntegerField(primary_key=True)
    name=models.CharField(max_length=100)

    def __str__(self):
        return self.name

class Dress(models.Model):
    dress=models.IntegerField(primary_key=True)
    description=models.TextField(max_length=100)
    image=models.URLField()
    price=models.FloatField()
    category=models.ForeignKey('Category', on_delete=models.CASCADE)
    STATUS_CHOICES = [
        ('rented', 'Rented'),
        ('returned', 'Returned'),
        ('available', 'Available'),
        ('Repair/Washing','Repair/Washing'),
    ]
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='available'
        )

    def __str__(self):
        return f"{self.dress} - {self.category.name} -{self.description}"
    
phone_validator=RegexValidator(
     regex=r'^(\+91\d{10}|\d{10})$',
     message="Phone number must be entered in the format '+919XXXXXXXXX' or 'xxxxxxxxxx'. (10 digits long)"
) 

class Rental(models.Model):
    dress_id=models.ForeignKey(Dress,on_delete=models.CASCADE,db_column='dress')
    store=models.ForeignKey(Store,on_delete=models.SET_NULL, null=True)
    start_date=models.DateField()
    return_date=models.DateField()
    Deposit_returned=models.BooleanField(default=False)
    is_returned=models.BooleanField(default=False)
    renter_name=models.CharField(max_length=100)
    renter_phone=models.CharField(
         max_length=13,
         validators=[phone_validator],
    )

    def clean(self):
        if not self.start_date or not self.return_date:
            raise ValidationError({
                'start_date': 'Start date is required.',
                'return_date': 'Return date is required.'
            })

        if self.start_date > self.return_date:
            raise ValidationError({
                'return_date': 'Return date must be after start date.'
            })

        if self.dress_id.status != 'available' and not self.pk:
            raise ValidationError('This dress is not available for rental.')

        overlapping = Rental.objects.filter(
            dress_id=self.dress_id,
            start_date__lt=self.return_date,
            return_date__gt=self.start_date,
        ).exclude(pk=self.pk)
            
        if overlapping.exists():
            raise ValidationError('This dress is already booked for these dates.')

    def save(self, *args, **kwargs):
        self.full_clean()  # This will call clean()
        is_new = self.pk is None
        super().save(*args, **kwargs)  # save Rental first

        # Case 1: New rental created → mark dress as rented
        if is_new:
            self.dress_id.status = "rented"
            self.dress_id.save()

        # Case 2: Rental marked as returned → mark dress as returned
        elif self.is_returned and self.dress_id.status == "rented":
            self.dress_id.status = "returned"
            self.dress_id.save()

    def __str__(self):
        return f"{self.renter_name} - {self.dress_id} from {self.start_date} to {self.return_date}"
