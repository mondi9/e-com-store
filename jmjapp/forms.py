from cProfile import label
from django import forms
from django.core.exceptions import ValidationError
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Fieldset, Row, Column, Submit
import re
from .models import Customer, SellerProfile


# Admin/Backoffice Form for Customer Management
class CustomerForm(forms.ModelForm):
    class Meta:
        model = Customer
        fields = [
            'first_name', 'last_name', 'email', 'phone', 'gender',
            'status', 'is_seller', 'verification', 'rating',
            'address', 'comments', 'profile_image'
        ]
        widgets = {
            'comments': forms.Textarea(attrs={'rows': 3}),
        }

    def _init_(self, *args, **kwargs):
        super()._init_(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.form_tag = False
        self.helper.layout = Layout(
            Fieldset('Personal Info',
                Row(
                    Column('first_name', css_class='col-md-6'),
                    Column('last_name', css_class='col-md-6'),
                ),
                Row(
                    Column('email', css_class='col-md-6'),
                    Column('phone', css_class='col-md-6'),
                ),
                'gender',
                'profile_image',
            ),
            Fieldset('Account Details',
                Row(
                    Column('status', css_class='col-md-4'),
                    Column('is_seller', css_class='col-md-4'),
                    Column('verification', css_class='col-md-4'),
                ),
                'rating',
            ),
            Fieldset('Other',
                'address',
                'comments',
            ),
            Submit('submit', 'Save', css_class='btn btn-primary')
        )

    def clean(self):
        cleaned_data = super().clean()
        email = cleaned_data.get("email")
        if email and Customer.objects.filter(email=email).exclude(pk=self.instance.pk).exists():
            raise ValidationError("A customer with this email already exists.")
        
        is_seller = cleaned_data.get("is_seller", False)
        rating = cleaned_data.get("rating")
        comments = cleaned_data.get("comments")

        if not is_seller:
            if rating:
                raise ValidationError("Only sellers can have a rating.")
            if comments:
                raise ValidationError("Only sellers can have comments.")

        return cleaned_data

    def clean_phone(self):
        phone = self.cleaned_data.get("phone")
        pattern = r'^(\+234\d{10}|0\d{10})$'
        if not phone or not re.match(pattern, phone):
            raise ValidationError("Enter a valid Nigerian phone number. Format: '‪+2348012345678‬' or '08012345678'.")
        return phone

    def save(self, commit=True):
        self.full_clean()  # Ensures validation happens
        return super().save(commit=commit)


#Frontend Profile Update Form for Customers In Frontend
class CustomerUserProfileForm(forms.ModelForm):
    class Meta:
        model = Customer
        fields = ['first_name', 'last_name', 'email', 'phone', 'gender', 'address', 'profile_image']

    def _init_(self, *args, **kwargs):
        super()._init_(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.form_tag = False
        self.helper.layout = Layout(
            Fieldset('Personal Info',
                Row(
                    Column('first_name', css_class='col-md-6'),
                    Column('last_name', css_class='col-md-6'),
                ),
                Row(
                    Column('email', css_class='col-md-6'),
                    Column('phone', css_class='col-md-6'),
                ),
                'gender',
                'profile_image',
                'address',
            ),
            Submit('submit', 'Save', css_class='btn btn-primary')
        )

    def clean_phone(self):
        phone = self.cleaned_data.get("phone")
        pattern = r'^(\+234\d{10}|0\d{10})$'
        if not phone or not re.match(pattern, phone):
            raise ValidationError("Enter a valid Nigerian phone number. Format: '+2348012345678' or '08012345678'.")
        return phone

    def clean_email(self):
        email = self.cleaned_data.get("email")
        if email and Customer.objects.filter(email=email).exclude(pk=self.instance.pk).exists():
            raise ValidationError("A customer with this email already exists.")
        return email

    def save(self, commit=True):
        self.full_clean()
        return super().save(commit=commit)
    
    
# sellers forms
INPUT_CLASSES = ' py-4 px-3 pe-2 rounded-3 form-control '
class SellerProfileForm(forms.ModelForm):
    class Meta:
        model = SellerProfile
        fields = [
            'business_name',
            'business_address',
            'tax_id',
            'contact_email',
            'contact_phone',
            'bank_account_number',
            'bank_name',
            'store_description',
            'store_logo',
            'store_banner',
            'business_doc',
            'id_doc',
            'terms_accepted',
        ]
    
        # widgets = {
        #     'business_address': forms.Textarea(attrs={'rows': 3, 'class': INPUT_CLASSES}),
        #     'store_description': forms.Textarea(attrs={'rows': 4, 'class': INPUT_CLASSES}),
        #     'business_name': forms.TextInput(attrs={'class': INPUT_CLASSES}),
        #     'tax_id': forms.TextInput(attrs={'class': INPUT_CLASSES}),
        #     'contact_email': forms.EmailInput(attrs={'class': INPUT_CLASSES}),
        #     'contact_phone': forms.TextInput(attrs={'class': INPUT_CLASSES}),
        #     'bank_account_number': forms.TextInput(attrs={'class': INPUT_CLASSES}),
        #     'bank_name': forms.TextInput(attrs={'class': INPUT_CLASSES}),
        #     'store_logo': forms.FileInput(attrs={'class': INPUT_CLASSES}),
        #     'store_banner': forms.FileInput(attrs={'class': INPUT_CLASSES}),
        #     'business_doc': forms.FileInput(attrs={'class': INPUT_CLASSES}),
        #     'id_doc': forms.FileInput(attrs={'class': INPUT_CLASSES}),
        #     'terms_accepted': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        # }
        widgets = {
            'business_address': forms.Textarea(attrs={
                'rows': 3,
                'class': INPUT_CLASSES,
                'placeholder': 'Enter your business address'
            }),
            'store_description': forms.Textarea(attrs={
                'rows': 4,
                'class': INPUT_CLASSES,
                'placeholder': 'Describe your store'
            }),
            'business_name': forms.TextInput(attrs={
                'class': INPUT_CLASSES,
                'placeholder': 'Business Name'
            }),
            'tax_id': forms.TextInput(attrs={
                'class': INPUT_CLASSES,
                'placeholder': 'Tax Identification Number'
            }),
            'contact_email': forms.EmailInput(attrs={
                'class': INPUT_CLASSES,
                'placeholder': 'Contact Email'
            }),
            'contact_phone': forms.TextInput(attrs={
                'class': INPUT_CLASSES,
                'placeholder': 'Contact Phone'
            }),
            'bank_account_number': forms.TextInput(attrs={
                'class': INPUT_CLASSES,
                'placeholder': 'Bank Account Number'
            }),
            'bank_name': forms.TextInput(attrs={
                'class': INPUT_CLASSES,
                'placeholder': 'Bank Name'
            }),
            'store_logo': forms.FileInput(attrs={
                'class': "form-control"
            }),
            'store_banner': forms.FileInput(attrs={
                'class': "form-control"
            }),
            'business_doc': forms.FileInput(attrs={
                'class': "form-control"
            }),
            'id_doc': forms.FileInput(attrs={
                'class': "form-control"
            }),
            'terms_accepted': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
        }

    def clean_terms_accepted(self):
        terms = self.cleaned_data.get('terms_accepted')
        if not terms:
            raise forms.ValidationError("You must accept the terms to proceed.")
        return terms