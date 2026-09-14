
from django.urls import path
from . import views

urlpatterns = [
    path('register', views.register, name='register'),
    path('', views.login, name='login'),
    path('index', views.detect, name='index'),
    path('logout', views.signout, name='logout'),
    path('email', views.email),
    path('detect', views.detect_view, name='detect'),
    path('history', views.history_view, name='history'),
    path('delete_record/<int:id>', views.delete_record, name='delete_record'),
    path('password', views.password, name='password'),
    path('forgotpassword', views.forgotpassword, name='forgotpassword'),
    path('resetpage', views.resetpage, name='resetpage'),
    path('resetpassword', views.resetPassword, name='resetpassword'),
]
