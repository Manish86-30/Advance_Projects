from django.urls import path
from .import views



urlpatterns = [
   path('home/', views.home, name='home'),
   path('category/<slug:category_slug>/', views.home, name='category_products'),
   path('product/category/<slug:slug>/', views.category_products, name='category_products'),
   path('search/', views.search, name='search'),
   path('product/category/<slug:category_slug>/', views.product_detail, name='products_by_category'),
   path('product/<slug:category_slug>/<slug:product_slug>/', views.product_detail, name='product_detail'),
   #path('<slug:category_slug>/<slug:product_slug>/', views.product_detail, name='product_detail'),
   path('submit_review/<int:product_id>/', views.submit_review, name='submit_review'),
   path('contact', views.contact_view, name='contact'),
   path('faqs/', views.faq_view, name='faqs'),
   path('about/', views.about_view, name='about'),
   path('subscribe/', views.subscribe_newsletter, name='subscribe'),


   
]

