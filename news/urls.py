from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('api/articles/', views.api_articles, name='api_articles'),
    path('api/categories/', views.api_categories, name='api_categories'),
]
