from django.urls import path
from . import views

urlpatterns = [
    path('', views.MenuItemListView.as_view(), name='home'),
    path('menu/', views.MenuItemListView.as_view(), name='menu-list'),
    
    path('cart/add/<int:pk>/', views.add_to_cart, name='add-to-cart'),
    path('cart/', views.cart_view, name='cart'),
    path('cart/update/<int:pk>/', views.update_cart_item, name='update-cart-item'),
    path('cart/remove/<int:pk>/', views.remove_from_cart, name='remove-from-cart'),
    path('checkout/', views.checkout, name='checkout'),
    
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('register/', views.register, name='register'),
    
    path('history/', views.OrderHistoryView.as_view(), name='order-history'),
]
