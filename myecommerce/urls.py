
# myecommerce/urls.py
from django.contrib import admin
from django.urls import path, include

# Gerekli importlar
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('eshop.urls')),  # Uygulama URL'lerinizin buraya dahil edildiğini varsayıyorum
    path('', include('django.contrib.auth.urls')),
]

# DEBUG=True olduğunda statik dosyaların sunulmasını sağlayan kısım. 
# BU KISIM, SİZİN PROBLEMİNİZİ ÇÖZMELİDİR.
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)