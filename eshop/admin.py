from django.contrib import admin #admin panelinin ana modülü
from .models import Product,Category,Cart,CartItem,Order,CustomUser #kendi tanımladığımız modeller
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin 
from .forms import CustomUserCreationForm,CustomUserChangeForm

class ProductAdmin(admin.ModelAdmin):
    list_display=('name','category','price','stock','available') #Admin panelinde ürün listesi sayfasında hangi alanların sütun olarak gösterileceğini belirler.
    list_filter=('available','category')#Liste sayfasının sağ kenarında filtreleme seçenekleri ekler. 
    #Kullanıcılar ürünleri mevcudiyet durumuna (available) veya kategorisine göre listeleyebilir.
    search_fields=('name','category__name') #kategori adına göre ve ürün ismine göre arama yapılması

class CategoryAdmin(admin.ModelAdmin):    
     list_display=('name','description')#Kategori listesi sayfasında görünecek sütunlar.
     search_fields=('name',)#: Kategori adına göre arama yapılmasını sağlar.


class CartItemInline(admin.TabularInline):
     model=CartItem
     extra=0

class CartAdmin(admin.ModelAdmin):
     list_display=('id','session_key','created','updated')
     search_fields=('session_key',)
     inlines=[CartItemInline]       


class OrderAdmin(admin.ModelAdmin):
     list_display=('id','full_name','email','paid','created')
     list_filter=('paid','created')
     search_fields=('full_name','email')
     readonly_fields=('cart','paid_amount') #Bir sipariş kaydı düzenlenirken veya incelenirken, bu alanların sadece okunabilir olmasını sağlar,
    # yani admin bu değerleri değiştiremez. Bu alanlar genellikle sistem tarafından otomatik doldurulur ve manuel müdahale istenmez.


#Bu sınıf, Django'nun varsayılan UserAdmin sınıfını (BaseUserAdmin) miras alarak,
#kendi özel kullanıcı modeliniz olan CustomUser'ı yönetmek için kullanılır.
class CustomUserAdmin(BaseUserAdmin):
     form=CustomUserChangeForm
     add_form=CustomUserCreationForm
     #kullnıcı formu için hangi alanların görüntüleneceğini ayarlamak için fields setlere ihtiyac var
     fieldsets=( #Kullanıcı düzenleme sayfasındaki alanların gruplandırılmasını sağlar.
          # Bu, uzun formları mantıksal bölümlere ayırarak okunabilirliği artırır:
          (None,{'fields':('username','password')}),
          ('Personel imfo',{'fields':('first_name','last_name','email','bio','location')}), #Kişisel bilgiler.
          ('Permissions',{'fields':('is_active','is_staff','is_superuser')}),  #İzin ayarları.
          ('Important dates',{'fields':('last_login','date_joined')}),
     )

     add_fieldsets=( #Yeni kullanıcı ekleme formunda gösterilecek ve gruplandırılacak alanları tanımlar. Yeni bir kullanıcı eklenirken, 
          #düzenleme sayfasından farklı bir alan seti (örneğin, şifre iki kez istenir: password1, password2) kullanılır.
          (None, {
               'classes':('wide',),
               'fields':('username','email','password1','password2','bio','location'),
          })
     )


     #list_display, search_fields, ordering: Kullanıcı listesi sayfasındaki görünümü ve arama/sıralama özelliklerini belirler.
     list_display=('username','email','bio','location','is_staff')
     search_fields=('username','email','bio','location')
     ordering=('username',)


#Dosyanın sonundaki bu kodlar, yukarıda tanımladığınız özelleştirmeleri Django admin paneline bağlar.
#admin.site.register(Model, ModelAdmin): Django'ya şunu söyler: 
# "Hey Django, admin panelinde Product modelini göstermek istediğimde, lütfen ayarları ve davranışı ProductAdmin sınıfında tanımladığım şekilde kullan!"
admin.site.register(Product,ProductAdmin)
admin.site.register(Category,CategoryAdmin)
admin.site.register(Cart,CartAdmin)
admin.site.register(Order,OrderAdmin)
admin.site.register(CustomUser,CustomUserAdmin)
