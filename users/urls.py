from django.urls import path

from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('users/', views.users_list, name='users_list'),
    path('profile/edit/', views.profile_edit, name='profile_edit'),
    path('profile/<slug:username>/', views.profile_detail, name='profile'),
    path('profile/<slug:username>/add-friend/', views.add_friend, name='add_friend'),
]
