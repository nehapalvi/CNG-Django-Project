from tabnanny import verbose
from django.db import models
from django.urls import reverse
from django.contrib.auth import get_user_model
from django.db.models.signals import post_save
from django.dispatch import receiver
import random
from django.utils.crypto import get_random_string
import uuid
from django.db.models.signals import post_save
from django.dispatch import receiver
# Create your models here.


User = get_user_model()


class Staff(models.Model):
    user = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name='staff')
    mobile = models.CharField(max_length=20)
    address = models.CharField(max_length=255)

    class Meta:
        verbose_name = 'Staff'
        verbose_name_plural = '1. Delivery Staff'

    def __str__(self):
        return self.user.username


def create_new_ref_number():
    return uuid.uuid4().hex[:11].upper()


class Connection(models.Model):
    STATUS_CHOICES = (
        ('1', 'Approved'),
        ('2', 'On Hold'),
        ('3', 'Rejected'),
    )

    user = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name='user_connection')
    connection_number = models.CharField(
        max_length=10,
        blank=True,
        editable=False,
        unique=True,
        default=uuid.uuid4
    )
    name = models.CharField(max_length=200)
    email = models.EmailField(max_length=200)
    mobile = models.CharField(max_length=20)
    gender = models.CharField(max_length=20)
    address = models.CharField(max_length=255)
    id_proof = models.ImageField(upload_to='connection')
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default='2')

    class Meta:
        verbose_name = 'Connection'
        verbose_name_plural = '2. New Connection'

    def get_absolute_url(self):
        return reverse('gas:view_connection', kwargs={'pk': self.pk})

    def __str__(self):
        return self.connection_number


class GasPrice(models.Model):
    title = models.CharField(max_length=50, default='Todays Price')
    price = models.FloatField()

    class Meta:
        verbose_name = 'GasPrice'
        verbose_name_plural = '3.Gas Price'

    def __str__(self):
        return f"{self.price}"


class GasReffiling(models.Model):
    reffiling_size = models.IntegerField()
    gas_price = models.ForeignKey('GasPrice', on_delete=models.CASCADE, null=True, blank=True)
    price = models.FloatField(default=None)
    image = models.ImageField(upload_to='gas', null=True, blank=True)

    class Meta:
        verbose_name = 'GasReffiling'
        verbose_name_plural = '4.Gas Reffiling'

    def save(self, *args, **kwargs):
        self.price = self.gas_price.price * self.reffiling_size
        super(GasReffiling, self).save(*args, **kwargs)

    def __str__(self):
        return f"{self.reffiling_size} -->> {self.price}TK"


# class Stock(models.Model):
#     gas_reffiling = models.ForeignKey(GasReffiling, on_delete=models.CASCADE)
#     quantity = models.PositiveIntegerField(default=1)

#     class Meta:
#         verbose_name = 'Stock'
#         verbose_name_plural = '4.Stock'

# class State(models.Model):
#     name = models.CharField(max_length=40)

#     class Meta:
#         verbose_name = 'State'
#         verbose_name_plural = '6. States'

#     def __str__(self):
#         return f'{self.name}'


class City(models.Model):
    # state = models.ForeignKey(State, on_delete=models.CASCADE)
    name = models.CharField(max_length=40)

    class Meta:
        verbose_name = 'City'
        verbose_name_plural = '6. Cities'

    def __str__(self):
        return f'{self.name}'


class GasStation(models.Model):
    # state = models.ForeignKey(State, on_delete=models.CASCADE)
    city = models.ForeignKey(City, on_delete=models.CASCADE)
    name = models.CharField(max_length=200)

    class Meta:
        verbose_name = "Gas Station"
        verbose_name_plural = "7. Gas Stations"

    def __str__(self):
        return f'{self.name}, {self.city}'


class Booking(models.Model):
    BOOKING_STATUS = (
        ('1', 'Confirmed'),
        ('2', 'Filled'),
    )
    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='user_bookings')
    connection = models.ForeignKey(Connection, on_delete=models.CASCADE)
    reffiling = models.ForeignKey(GasReffiling, on_delete=models.CASCADE)
    # state = models.ForeignKey(
    #     State, on_delete=models.SET_NULL, blank=True, null=True)
    city = models.ForeignKey(
        City, on_delete=models.SET_NULL, blank=True, null=True)
    gas_station = models.ForeignKey(
        GasStation, on_delete=models.SET_NULL, blank=True, null=True)
    # reffiling = models.IntegerField()
    booking_number = models.CharField(
        max_length=10,
        blank=True,
        editable=False,
        unique=True,
        default=uuid.uuid4
    )
    status = models.CharField(
        max_length=10, choices=BOOKING_STATUS, null=True, blank=True)
    staff = models.ForeignKey(
        Staff, on_delete=models.CASCADE, null=True, blank=True)
    # date = models.DateField(auto_now_add=True, auto_now=False)
    date = models.DateTimeField(auto_now_add=True, auto_now=False)

    class Meta:
        verbose_name = 'Booking'
        verbose_name_plural = '5. Bookings'
        permissions = (
            ("can_change_status", "Can Change Status"),
        )

    def __str__(self):
        return self.booking_number


# @receiver(post_save, sender=Booking)
# def update_stock(sender, instance, created, **kwargs):
#     stock_obj = Stock.objects.get(gas_reffiling=instance.reffiling)
#     stock_obj.quantity = stock_obj.quantity - 1
#     stock_obj.save()


# @receiver(post_save, sender=GasReffiling)
# def create_stock(sender, instance, created, **kwargs):
#     if created:
#         stock_obj = Stock.objects.create(gas_reffiling=instance)
