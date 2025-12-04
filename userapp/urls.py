from django.contrib.auth import views as auth_views
from .views import CustomLogoutView
from django.urls import path
from . import views
from .forms import LoginForm

urlpatterns = [
    # Signup
    path('signup/', views.signup_view, name='signup'),

    # Login
    path('login/', auth_views.LoginView.as_view(
        template_name='userapp/login.html',
        authentication_form=LoginForm
    ), name='login'),

    # Logout
    path('logout/', CustomLogoutView.as_view(next_page='login'), name='logout'),
    path('register/logout_confirmation/', views.logout_confirm, name='logout_confirmation'),

    # Email verification
    path('verify-email/<uidb64>/<token>/', views.verify_email_view, name='verify_email_view'),

    # Contact seller
    path('contact-seller/<int:product_id>/', views.contact_seller_view, name='contact_seller_view'),

    # Password reset & change
    path('password_reset/', auth_views.PasswordResetView.as_view(
        template_name='userapp/password_reset.html'
    ), name='password_reset'),

    path('password_reset/done/', auth_views.PasswordResetDoneView.as_view(
        template_name='userapp/password_reset_done.html'
    ), name='password_reset_done'),

    path('password_change/', auth_views.PasswordChangeView.as_view(
        template_name='userapp/password_change.html'
    ), name='password_change'),

    path('password_change/done/', auth_views.PasswordChangeDoneView.as_view(
        template_name='userapp/password_change_done.html'
    ), name='password_change_done'),

    path('password_confirm/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(
        template_name='userapp/password_reset_confirm.html'
    ), name='password_reset_confirm'),

    path('password_reset_complete/', auth_views.PasswordResetCompleteView.as_view(
        template_name='userapp/password_reset_complete.html'
    ), name='password_reset_complete'),

    # Miscellaneous
    path('test-email/', views.test_email_view, name='test_email'),
    path('duplicates/', views.duplicate_users_view, name='duplicate_users_emails'),
]
