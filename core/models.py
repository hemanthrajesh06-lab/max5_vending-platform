from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone = models.CharField(max_length=15, blank=True)
    address = models.TextField(blank=True)

    def __str__(self):
        return f'{self.user.username} Profile'

@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    instance.profile.save()


class Order(models.Model):
    DELIVERY_PARTNER_CHOICES = [
        ('dhl', 'DHL'),
        ('fedex', 'FedEx'),
        ('ups', 'UPS'),
        ('blue_dart', 'Blue Dart'),
        ('india_post', 'India Post'),
        ('other', 'Other'),
    ]
    PAYMENT_METHOD_CHOICES = [
        ('upi', 'UPI'),
        ('card', 'Credit/Debit Card'),
        ('cod', 'Cash on Delivery'),
    ]
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='orders')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    paid = models.BooleanField(default=False)
    payment_method = models.CharField(max_length=10, choices=PAYMENT_METHOD_CHOICES, default='cod')
    transaction_id = models.CharField(max_length=100, blank=True)
    upi_id = models.CharField(max_length=50, blank=True)

    card_last4 = models.CharField(max_length=4, blank=True)
    delivery_partner = models.CharField(max_length=20, choices=DELIVERY_PARTNER_CHOICES, blank=True, null=True)
    tracking_number = models.CharField(max_length=100, blank=True)
    estimated_delivery = models.DateField(blank=True, null=True)

    def __str__(self):
        return f'Order {self.id} by {self.user.username}'

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey('Product', on_delete=models.CASCADE)
    quantity = models.IntegerField(default=1)
    price = models.DecimalField(max_digits=10, decimal_places=2)  # price at time of order

    def __str__(self):
        return f'{self.quantity} x {self.product.name}'
    
class Product(models.Model):
    CATEGORY_CHOICES = [
        ('groceries', 'Groceries'),
        ('electronics', 'Electronics'),
        ('stationery', 'Stationery'),
        ('snacks', 'Snacks and Bites'),
        ('food_delivery', 'Food Delivery'),
        ('shopping', 'Shopping'),
        ('beverages', 'Beverages'),
    ]
    name = models.CharField(max_length=200)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='groceries')
    image = models.ImageField(upload_to='products/', blank=True, null=True)
    stock = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name
class Store(models.Model):
    name = models.CharField(max_length=200)
    address = models.TextField()
    description = models.TextField(blank=True)
    latitude = models.FloatField(blank=True, null=True)   # for future geolocation
    longitude = models.FloatField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class StoreProduct(models.Model):
    store = models.ForeignKey(Store, on_delete=models.CASCADE, related_name='store_products')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    price = models.DecimalField(max_digits=10, decimal_places=2)  # store‑specific price
    stock = models.IntegerField(default=0)

    class Meta:
        unique_together = ('store', 'product')  # a product appears once per store

    def __str__(self):
        return f"{self.product.name} at {self.store.name}"