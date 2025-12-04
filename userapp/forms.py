from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm,AuthenticationForm
from django.core.exceptions import ValidationError
from jmjapp.models import Customer

# Login form for customer or user
class LoginForm(AuthenticationForm):
    username = forms.CharField(max_length=100, widget=forms.TextInput(attrs={
        'class': 'form-control py-4 px-3 rounded-3 py-sm-3 px-sm-2',
        'placeholder': 'Username'
    }))
    password = forms.CharField(label='Password', widget=forms.PasswordInput(attrs={
        'class': 'form-control py-4 px-3 rounded-3 py-sm-3 px-sm-2',
        'placeholder': 'Password'
    }))



 # register form for customer or user
class CustomerUserRegisterForm(UserCreationForm):
    
    email = forms.EmailField(required=True, label='Email', widget=forms.EmailInput(attrs={
            'class': 'form-control py-4 px-3 pe-2 rounded-3',
            'placeholder': 'Email'
        })
    )

    password1 = forms.CharField(label='Password', widget=forms.PasswordInput(attrs={
        'class': 'form-control py-4 px-3 pe-2 rounded-3',
        'placeholder': 'Password'
    }))
    password2 = forms.CharField(label='Confirm Password', widget=forms.PasswordInput(attrs={
        'class': 'form-control py-4 px-3 pe-2 rounded-3',
        'placeholder': 'Confirm Password'
    }))

    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2')
        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'form-control py-4 px-3 pe-2 rounded-4 ',
                'placeholder': 'Username'
            }),
        }
        
        
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if not email:
           raise ValidationError("Email is required.")
        if User.objects.filter(email=email).exists():
           raise ValidationError("A user with this email already exists.")
       
        return email
        
    
    def clean_username(self):
        username = self.cleaned_data.get('username')
        if User.objects.filter(username=username).exists():
            raise ValidationError('A user with this username already exists.')
        
        return username
    
    def clean_password2(self):
        password1 = self.cleaned_data.get('password1')
        password2 = self.cleaned_data.get('password2')

        if password1 and password2 and password1 != password2:
            raise ValidationError("Passwords do not match.")
        
        return password2

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.username = self.cleaned_data['username']
        user.set_password(self.cleaned_data['password1'])

        if commit:
           user.save()

        return user
    
     
class ContactSellerForm(forms.Form):
    subject = forms.CharField(max_length=100, label='Subject' ,widget=forms.TextInput(attrs={
        'class': 'form-control py-4 px-3 rounded-3 py-sm-3 px-sm-2',
        'placeholder': 'Subject of your message'
    }))
    message = forms.CharField(label='Message',widget=forms.Textarea(attrs={
        'class':'form-control py-4 px-3 rounded-3 py-sm-3 px-sm-2',
        'Placeholder':'Your message to the seller'}))