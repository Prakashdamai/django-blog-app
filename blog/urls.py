from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('new/', views.create_post, name='create_post'),
    path('edit/<int:post_id>/', views.edit_post, name='edit_post'),
    path('delete/<int:post_id>/', views.soft_delete_post, name='soft_delete_post'),

    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('register/', views.User_register, name='register'),

    path('subscription/', views.subscription_page, name='subscription'),

    # ✅ PAYMENT PAGE (THIS FIXES YOUR ERROR)
    path('payment/basic/', views.basic_payment_page, name='basic_payment'),

    # ✅ MAIL SUCCESS PAGE
    path('mail/success/', views.mail_success, name='mail_success'),
]
