from django.urls import path
from . import views

urlpatterns = [
    path('', views.product_list, name='product_list'),  # Trang danh sách sản phẩm
    path('product/<int:id>/', views.product_detail, name='product_detail'),  # Trang chi tiết sản phẩm
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('add-to-cart/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/', views.view_cart, name='view_cart'),
    path('remove-from-cart/<int:product_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('cart/update/<int:product_id>/', views.update_cart, name='update_cart'),
    path('category/<str:category_name>/', views.category_products, name='category_products'),
    path('search/', views.search_products, name='search_products'),
    path('checkout/', views.checkout_view, name='checkout'),
    path('manage/orders/', views.order_list, name='order_list'),
    path('orders/', views.my_orders_view, name='my_orders'),
    path('orders/<int:order_id>/cancel/', views.cancel_order_view, name='cancel_order'),
    path('orders/<int:order_id>/edit/', views.edit_order_view, name='edit_order'),
    path('order/<int:order_id>/cancel/', views.cancel_order, name='cancel_order'),
    
    # User profile URLs
    path('profile/', views.profile_view, name='profile'),
    path('profile/edit/', views.edit_profile_view, name='edit_profile'),
    path('profile/change-password/', views.change_password_view, name='change_password'),
    path('profile/reviews/', views.user_reviews_view, name='user_reviews'),
    path('profile/reviews/<int:review_id>/delete/', views.delete_review, name='delete_review'),
    path('profile/orders/<int:order_id>/', views.order_detail, name='order_detail'),
]
