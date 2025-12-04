from django.db import models

# Create your models here.
# Create your models here.
# Create your models here.


from jmjapp.models import Customer # importing the custom user model
from product.models import Product
# Create your models here.

# Cart model to store the cart details of the customer  
class Cart(models.Model):
    customer = models.OneToOneField(Customer, related_name='cart', on_delete=models.CASCADE, null=True, blank=True)
    created_date = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)
    total_price = models.DecimalField(default=0 ,max_digits=10 , decimal_places=2)
    status = models.CharField(max_length=10, choices=[('active','Active'),('inactive','Inactive')], default='active')
    is_ordered = models.BooleanField(default=False)
    is_paid = models.BooleanField(default=False)
    
    def update_total_price(self):
        #    calculate and update the cart's total price.
        total = sum(item.calculate_total_price() for item in self.items.all())
        self.total_price = total
        self.save()
    
    def __str__(self):
        return f'Cart: {self.id} - Customer: {self.customer}'
    
    class Meta:
        db_table = 'cart'
        ordering = ['-created_date']
        verbose_name = 'cart'
        verbose_name_plural = 'carts'
        
        
# CartItem model to store the items in the cart    
        
class CartItem(models.Model):
    cart = models.ForeignKey(Cart,related_name='items', on_delete=models.CASCADE)
    product = models.ForeignKey(Product, related_name='cart_items', on_delete=models.SET_NULL, null=True)
    quantity = models.PositiveIntegerField(default=1)
    added_date = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)
    price = models.DecimalField(default=0 ,max_digits=10 , decimal_places=2)
    
    def get_price(self):
        # Returns the current price of the product.
        if self.product:
            return self.product.price
        return 0

    def calculate_total_price(self):
        # Calculate total price for this item.
        if self.product:
            return self.product.price * self.quantity
        return 0
    
    def __str__(self):
        return f"{self.quantity} x {self.product.name if self.product else 'Deleted Product'} in Cart {self.cart.id}"

    
    class Meta:
        db_table = 'cartitem'
        ordering = ['-added_date']
        verbose_name = 'cart item'
        verbose_name_plural = 'cart items'
      