from django import forms
from .models import Product


INPUT_CLASSES = 'form-control py-4 px-3 rounded-3 py-sm-3 px-sm-2 my-2 border border-1 border-secondary bg-light text-dark'  


class NewProductForm(forms.ModelForm):
    
    class Meta:
        model = Product
        fields = [
            'name',
            'description',
            'price',
            'category',
            'quantity',
            'image',
            'is_sold'
        ]

        labels = {
            'name': 'Product Name',
            'description': 'Product Description',
            'price': 'Price',
            'category': 'Category',
            'quantity':'Quantity',
            'image': 'Product Image',
            'is_sold': 'Is Sold'
        }

        widgets = {
            'name': forms.TextInput(attrs={'class': INPUT_CLASSES}),
            'description': forms.Textarea(attrs={'class': INPUT_CLASSES}),
            'price': forms.TextInput(attrs={'class': INPUT_CLASSES}),
            'category': forms.Select(attrs={'class': INPUT_CLASSES}),
            'quantity': forms.NumberInput(attrs={'class': INPUT_CLASSES}),
            'image': forms.FileInput(attrs={'class': INPUT_CLASSES}),
            
        }

class EditProductForm(forms.ModelForm):
    
    class Meta:
        model = Product
        fields = [
            'name',
            'description',
            'price',
            'category',
            'image',
            'is_sold'
        ]

        labels = {
            'name': 'Product Name',
            'description': 'Product Description',
            'price': 'Price',
            'category': 'Category',
            'image': 'Product Image',
            'is_sold': 'Is Sold'
        }

        widgets = {
            'name': forms.TextInput(attrs={'class': INPUT_CLASSES}),
            'description': forms.Textarea(attrs={'class': INPUT_CLASSES}),
            'price': forms.TextInput(attrs={'class': INPUT_CLASSES}),
            'category': forms.Select(attrs={'class': INPUT_CLASSES}),
            'image': forms.FileInput(attrs={'class': INPUT_CLASSES}),
            }