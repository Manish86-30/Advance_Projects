from django.urls import path
from . import views

urlpatterns = [
    path('category/<slug:category_slug>/', views.products_by_category, name='products_by_category'),
    #path('category/<slug:category_slug>/', views.category_products, name='category_products'),
    #path('<slug:category_slug>/', views.category_products, name='products_by_category'),
    #path('category/women/', views.women_products, name='women_category'),
    #path('category/men/', views.men_products, name='men_category'),
    #path('category/accessories/', views.accessories_products, name='accessories_category'),
    
    
]