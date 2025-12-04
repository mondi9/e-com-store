from tabnanny import verbose
from django.core.validators import RegexValidator, MaxValueValidator
from django.db import models
from django.contrib.auth.models import User



# complated good and verified 

# validate phone number format in a verified manner
phone_validator = RegexValidator(
    regex=r'^(?:\+?\d{1,4}[\s\-]?)?(\d{3}[\s\-]?)?\d{3}[\s\-]?\d{4}$',
     message="Phone number must be in the format: '+999999999' for international or '999-999-9999' for local numbers Up to 20 digits allowed."
    
)
# This helps to indicate a new user or customer status choices 
STATUS_CHOICES = [
        ('new', 'New User'),
        ('active', 'Active'),
        ('inactive', 'Inactive'),
        ('suspended', 'Suspended'),
        ('deleted', 'Deleted'),
    ]
ROLE_CHOICES = [
    ('customer', 'customer'),
    ('seller', 'seller')
]
    

# user model or customer model
class Customer(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True) # link user to each customer
    first_name = models.CharField(max_length=50, null=False)
    last_name = models.CharField(max_length=50, null=False)
    email = models.EmailField(max_length=100, null=False ,unique=True,db_index=True)
    address = models.CharField(max_length=255, default='', blank=True, null=True)
    phone = models.CharField(max_length=20, unique=True ,validators=[phone_validator], null=False,db_index=True)
    gender = models.CharField(max_length=10, choices=[('m', 'Male'), ('f', 'Female')], blank=True)
    profile_image = models.ImageField(upload_to='profile_images/',blank=True, null=True, default='profile_images/default_profile.png')
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='new', db_index=True)
    is_seller = models.BooleanField(default=False, db_index=True, choices=[(True, 'Yes'), (False, 'No')])
    role = models.CharField(max_length=10,choices=ROLE_CHOICES, default='customer' )
    created_date = models.DateTimeField(auto_now_add=True)
    rating = models.PositiveIntegerField(default=0, validators=[MaxValueValidator(5)])
    verification = models.BooleanField(default=False)
    comments = models.TextField(blank=True, null=True)
    
    class Meta:
        db_table = 'customer'
        verbose_name = 'Customer'
        verbose_name_plural = 'Customers'
        ordering = ['-created_date']
        
    
    def __str__(self):
       if self.first_name and self.last_name:
          return f'{self.first_name.strip()} {self.last_name.strip()}'
       return self.email
   
   
   
   
class SellerProfile(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending Approval'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]

    customer = models.OneToOneField(Customer, on_delete=models.CASCADE)
    business_name = models.CharField(max_length=150)
    business_address = models.TextField()
    tax_id = models.CharField(max_length=50, blank=True, null=True)
    contact_email = models.EmailField(blank=True, null=True)
    contact_phone = models.CharField(max_length=20, blank=True, null=True)
    website = models.URLField(blank=True, null=True)  # <--- add this
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    notify_on_approval = models.BooleanField(default=False)  # <-- add this


    # Banking
    bank_account_number = models.CharField(max_length=50, blank=True, null=True)
    bank_name = models.CharField(max_length=100, blank=True, null=True)

    # Store
    store_description = models.TextField(blank=True, null=True)
    store_logo = models.ImageField(upload_to="store_logos/", blank=True, null=True)
    store_banner = models.ImageField(upload_to="store_banners/", blank=True, null=True)

    # Compliance
    business_doc = models.FileField(upload_to="seller_documents/", blank=True, null=True)
    id_doc = models.FileField(upload_to="seller_id_docs/", blank=True, null=True)
    terms_accepted = models.BooleanField(default=False)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    admin_notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    


    class Meta:
        db_table = 'seller_profile'
        ordering = ['-created_at']
        unique_together = ('customer', 'business_name')
        verbose_name = 'Seller Profile'
        
    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # Update customer.is_seller if approved
        if self.status == 'approved' and not self.customer.is_seller:
            self.customer.is_seller = True
            self.customer.save()
        elif self.status != 'approved' and self.customer.is_seller:
            # Remove seller permission if unapproved
            self.customer.is_seller = False
            self.customer.save()

    def __str__(self):
        return self.business_name
    

class FAQ(models.Model):
    question = models.CharField(max_length=255)
    answer = models.TextField()

    def __str__(self):
        return self.question
      
    class Meta:
        db_table = 'faq'
        verbose_name = 'FAQ'
        verbose_name_plural = 'FAQs'
           

        
