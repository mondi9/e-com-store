from django.db import models
import datetime
from django.core.validators import MinValueValidator
from jmjapp.models  import Customer
#from product.models import Product # importing the product model
from datetime import date
import uuid




# complated good and verified 
    # product Order  choices
STATUS_CHOICES = [
    ('pending', 'Pending'),
    ('shipping', 'Shipping'),
    ('delivered', 'Delivered'),
    ('cancelled', 'Cancelled'),
    #('paid', 'Paid'),
]

#product ordered by user or customer models
class Order(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE)
    order_date = models.DateField(default=datetime.date.today)
    phone = models.CharField(max_length=20, default='', blank=True, null=True)
    address = models.CharField(max_length=100, default='',blank=True, null=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    
   
    def _str_(self):
        return f'Order {self.id}'
    # ###################################
    # the change i made in this model
    def get_total_amount(self):
        return sum(item.get_total_price() for item in self.items.all())
    ########################################################
    class Meta:
        db_table = 'order'
        ordering = ['-order_date']
        verbose_name_plural = 'orders'
        verbose_name = 'Order'
        
    
        
    
    

# each product ordered by user or customer model
# stores the price at the time of purchase
class OrderItem(models.Model):
    order = models.ForeignKey(Order, related_name='items', on_delete=models.CASCADE)
    product = models.ForeignKey("product.Product", on_delete=models.CASCADE)
    quantity  = models.IntegerField(default=1)
    price = models.DecimalField(default=0.00, decimal_places=2, max_digits=10)
    
    def get_total_price(self):
        return  self.price * self.quantity 
    
    def _str_(self):
        return f'{self.quantity} of {self.product.name} in Order: {self.order.id}'
    
    class Meta:
        db_table = 'orderitem'
        ordering = ['-quantity']
        verbose_name_plural = 'order items'
        verbose_name = 'Order Item'

    

##############################################################


PAYMENT_TYPE_CHOICE = [
    ('paystack','PayStack'),
    ('paypal','PayPal'),
    ('bank_transfer','Bank Transfer')
]   
# payment status field choice of the customer
PAYMENT_STATUS_CHOICES = [
    ('pending','Pending'),
    ('completed','Completed'),
    ('failed','Failed'),
    ('refunded','Refunded'),
    ('canceled','Canceled'),
]
# this stores the payment mothed of the customer
class  CustomerPayment(models.Model):
    customer = models.ForeignKey(Customer, related_name='customer_payments',on_delete=models.PROTECT)
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="payments")
    amount = models.DecimalField(
        decimal_places=2, 
        max_digits=10, default=1.00,
        validators=[MinValueValidator(0.01)])
    order = models.ForeignKey("order.Order", on_delete=models.CASCADE, related_name="payments", null=True, blank=True)  
    payment_type = models.CharField(max_length=50, choices=PAYMENT_TYPE_CHOICE, default='paypal', null=False)
    provider = models.CharField(max_length=100)
    account = models.CharField(max_length=50 , blank=True, null=True)
    payment_date = models.DateField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)  
    status = models.CharField(max_length=10, choices=PAYMENT_STATUS_CHOICES,default='pending',db_index=True)
    # add new field to store payment gateway reference or transaction ID
    reference = models.CharField(max_length=100, unique=True,  default=uuid.uuid4, editable=False)
    
    
    
    class Meta:
        db_table = 'customer_payment'
        verbose_name = 'Customer Payment'
        verbose_name_plural = 'Customer Payments'
    
    def _str_(self):
        customer_email = self.customer.email if self.customer else "(No Customer)"
        return f"{self.payment_type} by {self.provider} for {customer_email}({self.status})"
    
    
#############################################################
# payment details of the order

class PaymentDetails(models.Model):
    order = models.OneToOneField(Order, related_name='payment_details', on_delete=models.CASCADE)
    ## link to saved payment method i added this part
    customer_payment = models.ForeignKey(
        CustomerPayment, related_name='payments',
        on_delete=models.SET_NULL, null=True, blank=True
    )  # link to saved payment method

    amount = models.DecimalField(decimal_places=2, max_digits=10)
    provider = models.CharField(max_length=100)  # e.g. Paystack, PayPal
    status = models.CharField(
        max_length=10,
        choices=[('completed','Completed'),('pending','Pending'),('failed','Failed')],
        default='pending'
    )
    added_date = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'payment_details'
        ordering = ['-added_date']
        verbose_name_plural = 'Payment Details'

    def _str_(self):
        return f'Payment for Order {self.order.id} ({self.status})'
    
    #######################################################