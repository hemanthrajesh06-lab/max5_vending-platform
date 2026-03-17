from django.urls import path
from . import views

urlpatterns = [
    path('', views.homepage, name='homepage'),
    path('explore/', views.explore, name='explore'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('explore/', views.explore, name='explore'),
    path('cart/', views.cart_view, name='cart'),
    path('add-to-cart/', views.add_to_cart, name='add_to_cart'),
    path('update-cart/', views.update_cart, name='update_cart'),
    path('checkout/', views.checkout, name='checkout'),
    path('settings/', views.settings_view, name='settings'),
    path('register/', views.register, name='register'),
    path('stores/', views.store_list, name='stores'),
    path('store/<int:store_id>/', views.store_detail, name='store_detail'),
    path('checkout/', views.checkout, name='checkout'),
]