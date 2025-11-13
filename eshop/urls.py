from django.urls import path
from .views import  product_list,product_list_by_category,product_detail,product_delete,cart_add,cart_detail,cart_remove,cart_update,checkout,register,login_view,logout_view,orders_list,add_category,add_product,profile_view

urlpatterns=[
      # E-Ticaret Temel İşlemleri
    path('', product_list, name='product_list'),
    path('register/', register, name='register'),
    path('login/', login_view, name='login'),
    path('logout/', logout_view, name='logout'),

  # Yönetim İşlemleri
    path('add-product/', add_product, name='add_product'),
    path('add-category/', add_category, name='add_category'),
    
     # Ürün ve Kategori Detayları (Çakışma Giderildi)
    path('category/<int:category_id>/', product_list_by_category, name='product_list_by_category'),
    path('product/<int:id>/', product_detail, name='product_detail'), 

  # DÜZELTME 2: Silme URL'si detay URL'sinden ayrıldı
    path('product/<int:id>/delete/', product_delete, name='product_delete'),

   # Sepet İşlemleri
    path('cart/', cart_detail, name='cart_detail'),
    path('cart/add/<int:product_id>/', cart_add, name='cart_add'),
    path('cart/remove/<int:product_id>/', cart_remove, name='cart_remove'),

    # DÜZELTME 1: cart_update URL'si parametresiz hale getirildi
    path('cart/update/', cart_update, name='cart_update'),

    # Ödeme ve Sipariş İşlemleri
    path('checkout/', checkout, name='checkout'),
    path('orders/', orders_list, name='orders_list'),

    path('profile/', profile_view, name='profile')
        

]