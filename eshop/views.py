from django.shortcuts import render,get_object_or_404,redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required #user oluşturma silme değiştirmek için
from django.contrib.auth import login as auth_login,authenticate,logout
from .models import Product,Category,Cart,CartItem,Order,OrderItem
from .forms import OrderForm,ProductForm,CustomUserCreationForm,AuthenticationForm,CategoryForm
from django.http import JsonResponse
from decimal import Decimal 

import logging
logger=logging.getLogger(__name__)
#ekranda ürünler otomatik görünlmeli o yüzden productList kısmı gelmeli




@login_required
def profile_view(request):
    # request.user, giriş yapmış olan kullanıcı nesnesidir.
    user = request.user
    
    context = {
        'user': user,
        # İleride eklenebilecek formlar için boş bir form da gönderilebilir
        # 'form': UserUpdateForm(instance=user) 
    }
    return render(request, 'eshop/profile.html', context)



def product_listk(request):
    products=Product.objects.filter(available=True) #available'si true olan bütün ürünleri ekranda gösterecek
    return render(request,'eshop/product_list.html',{'products':products})



# Ana ürün listesi view'iniz (Tüm kategorileri çekmek için düzenlendi)
def product_list(request):
    products = Product.objects.filter(available=True)
    categories = Category.objects.all() # Tüm kategorileri çekiyoruz
    
    context = {
        'products': products,
        'categories': categories,  # HTML'e gönder
        'current_category': None   # Aktif kategori yok
    }
    return render(request, 'eshop/product_list.html', context)


def product_list_by_category(request, category_id):
    # Kategoriye göre filtreleme view'i
    
    # Tüm kategorileri çekiyoruz (Navbar'ı doldurmak için)
    categories = Category.objects.all() 
    
    category = get_object_or_404(Category, id=category_id)
    products = category.products.filter(available=True)
    
    context = {
        'products': products,
        'category': category,      # Aktif kategori
        'categories': categories   # Navbar için tüm kategorileri gönder
    }
    return render(request, 'eshop/product_list.html', context)



#ürünleri kategorilerine göre fitreleme
def product_list_by_categoryk(request,category_id):
    category=get_object_or_404(Category,id=category_id)
    products=category.products.filter(available=True)
    return render(request,'eshop/product_list.html',{'products':products,'category':category})

#ürün detayına gidebilmek için gerekli
def product_detail(request,id):
    product=get_object_or_404(Product,id=id , available=True)
    return render(request, 'eshop/product_detail.html', {'product':product})

#prduct listemize yeni bir ürün ekleme
def add_product(request):
    if request.method=="POST":
      form=ProductForm(request.POST,request.FILES)
      if form.is_valid():
          form.save()
          messages.success(request, 'Ürün başarıyla eklendi.')
          return redirect('product_list')
      else:
          messages.error(request, 'Formda bir hata oluştu. Lütfen tekrardan seçim yapın.')
    else:
        form=ProductForm()


    return render(request, 'eshop/add_product.html', {'form':form})          


def product_delete(request, id):
    product=get_object_or_404(Product, id=id)
    if  request.method=="POST":
        product.delete()
        return redirect('product_list')
    return redirect('product_list')


def  add_category(request):
    if request.method=="POST":
        form=CategoryForm(request.POST)
        if form.is_valid(): 
          form.save()
          messages.success(request, 'Kategori başarıyla eklendi.')
          return redirect('product_list')
        else:
          messages.error(request, 'Formda bir hata oluştu. Lütfen tekrardan seçim yapın.')
    else:
        form=CategoryForm()
    return render(request, 'eshop/add_category.html', {'form':form})          
 
#
#def cart_detail(request):
#    cart,created=Cart.objects.get_or_create(session_key=request.session.session_key)
#    return render(request, 'eshop/cart_detail.html',{'cart':cart})
#

#def cart_add(request,product_id): #ürünler carta ürün id'sine göre eklenecek
#    cart,created=Cart.objects.get_or_create(session_key=request.session.session_key)
#    product=get_object_or_404(Product,id=product_id)
#    cart_item,created=CartItem.objects.get_or_create( cart=cart,product=product,)
#    cart_item.save()
#    messages.success(request, 'Ürün karta eklendi')   
#    return redirect('cart_detail')

def cart_add(request, product_id):
    # 1. Session Kontrolü: Session key'in varlığını garantileyin.
    if not request.session.session_key:
        request.session.create()
        
    session_key = request.session.session_key
    
    # 2. Cart Nesnesini Alın
    cart, created = Cart.objects.get_or_create(session_key=session_key)
    product = get_object_or_404(Product, id=product_id)
    
    # 3. CartItem'ı Bulma veya Oluşturma
    # Sadece Cart ve Product'a göre arama yapıyoruz. 
    cart_item, created = CartItem.objects.get_or_create(
        cart=cart, 
        product=product,
    )
    
    # 4. Miktar Mantığı (ZORUNLU DÜZELTME)
    if created:
        # Yeni oluşturulduysa, miktar zaten modeldeki default değeri (genellikle 1) alır.
        # Bu satır (quantity=1) modelinizin içindeki default değere bağlıdır.
        # Eğer CartItem'da quantity alanı yoksa, burayı kaldırın.
        if hasattr(cart_item, 'quantity') and cart_item.quantity == 0:
             cart_item.quantity = 1
    else:
        # Eğer öğe zaten varsa (created=False), miktarı artırın.
        if hasattr(cart_item, 'quantity'):
            cart_item.quantity += 1

    cart_item.save()
    
    messages.success(request, f'{product.name} sepete eklendi.') 
    return redirect('cart_detail')


def cart_detail(request):
    # Eğer session key yoksa, get_or_create yeni bir boş sepet oluşturur.
    # Bu, kullanıcı giriş yapmasa bile sepetin çalışmasını sağlar.
    if not request.session.session_key:
        request.session.create()
        
    session_key = request.session.session_key
    
    cart, created = Cart.objects.get_or_create(session_key=session_key)
    
    return render(request, 'eshop/cart_detail.html', {'cart': cart})

def cart_remove(request, product_id):
    # Sepeti oluştur veya mevcut sepeti al (get_or_create bir tuple döndürür)
    # [0] => cart objesi, [1] => oluşturuldu mu? (True/False)
    cart_tuple = Cart.objects.get_or_create(session_key=request.session.session_key)
    cart = cart_tuple[0]

    # Ürünü ve o ürüne ait sepet öğesini bul
    product = get_object_or_404(Product, id=product_id)
    
    # Sepet öğesini sil
    # Sepette bu ürünün olup olmadığını kontrol etmeliyiz
    try:
        cart_item = CartItem.objects.get(cart=cart, product=product)
        cart_item.delete()
        messages.success(request, 'Ürün başarıyla sepetten kaldırıldı.')
    except CartItem.DoesNotExist:
        messages.warning(request, 'Kaldırmaya çalıştığınız ürün sepette bulunamadı.')
    
    # İşlemden sonra sepet detay sayfasına yönlendir
    return redirect('cart_detail') # 'cart_detail' yerine kendi URL adınızı yazın


def cart_removek(request,product_id): #siparişi iptal etme 
    cart=Cart.objects.get_or_create(session_key=request.session.session_key)
    product=get_object_or_404(Product,id=product_id)
    cart_item=get_object_or_404(CartItem,cart=cart,product=product)
    cart_item.delete()
    messages.success(request, 'Ürün başarıyla sepetten kaldırıldı')   


def cart_updatek(request): #carta eklenen ürünlerin azaltılıp arttırılması. Bu ürünlerin sayısına göre fiyatın değişimi    
    if request.method=="POST":
        cart=Cart.objects.get(session_key=request.session.session_key)
        for key, value in  request.POST.items():
            if key.startswith('quantity_'):
                product_id=key.split('_')[1]
                quantity=int(value)
                product=get_object_or_404(Product,id=product_id)
                cart_item,created=CartItem.objects.get_or_create(cart=cart,product=product)
                cart_item.quantity=quantity
                cart_item.save()
                messages.success(request,f'ürün sayısı başarıyla güncellendi{product.name}')
        return redirect('cart_detail')
    return redirect('cart_detail')        
# ------ CART_UPDATE FONKSİYONU GÜNCELLENDİ (VERİ KAYDINI SAĞLAMLAŞTIRDIK) ------

def cart_update(request):
    """Updates the quantity of a single CartItem via AJAX and returns JSON."""
    # Sadece POST ve AJAX isteklerini kabul et
    if request.method == 'POST' and request.headers.get('x-requested-with') == 'XMLHttpRequest':
        
        item_pk = request.POST.get('item_pk')
        quantity = request.POST.get('quantity')

        if not item_pk or quantity is None:
            return JsonResponse({'success': False, 'message': 'Missing item ID or quantity.'}, status=400)
        
        try:
            # Session'a ait sepeti bul
            cart = get_object_or_404(Cart, session_key=request.session.session_key)
            # Güncellenecek CartItem'ı bul
            item = get_object_or_404(CartItem, pk=item_pk, cart=cart)
            
            # Miktarı integer'a dönüştür
            new_quantity = int(quantity)

            if new_quantity > 0:
                # Miktarı veritabanında güncelle
                item.quantity = new_quantity
                item.save() # KRİTİK: Değişiklik kalıcı olarak kaydediliyor.
                
                # Başarılı JSON yanıtı hazırla
                return JsonResponse({
                    'success': True,
                    'message': f'Quantity updated for {item.product.name} to {new_quantity}.',
                    # JavaScript'in kolayca işleyebilmesi için float() ile kesinleştiriyoruz.
                    'item_total': float(item.total_price()),
                    'cart_total': float(cart.get_total_cost()),
                })
            else:
                # Miktar 0 veya altına düşerse silme işlemi yap
                item_name = item.product.name
                item.delete()
                
                # Silme sonrası sepetin yeni toplamını hesapla
                new_cart_total = float(cart.get_total_cost())

                return JsonResponse({
                    'success': True,
                    'message': f'{item_name} removed from cart.',
                    'item_total': 0.0, 
                    'cart_total': new_cart_total,
                    'removed': True
                })

        except (ValueError, Cart.DoesNotExist, CartItem.DoesNotExist) as e:
            # Veri dönüşümü veya nesne bulunamaması hatası
            return JsonResponse({'success': False, 'message': f'Server error: Item not found or invalid data.'}, status=400)
        except Exception as e:
            # Beklenmedik diğer hatalar
            return JsonResponse({'success': False, 'message': 'An unexpected server error occurred.'}, status=500)

    # Geçerli bir AJAX POST isteği değilse, sepet detayına yönlendir
    return redirect('cart_detail')



def checkout(request):
    try:
        cart = Cart.objects.get(session_key=request.session.session_key)
    except Cart.DoesNotExist:
        messages.error(request, 'Sepet bulunamadı.... Lütfen tekrar ürün ekleyiniz')
        return redirect('cart_detail')
    
    # Sepet toplamını al (float/int gelebilir)
    cart_total = cart.get_total_cost() 
    
    if request.method == 'POST':
        form = OrderForm(request.POST) 
        if form.is_valid(): 
            order = form.save(commit=False)
            order.cart = cart
            
            # *** HATANIN GİDERİLDİĞİ KISIM: Değeri Decimal'a çeviriyoruz ***
            # Veri tipinden bağımsız olarak Decimal'a çevirerek IntegrityError'ı engelliyoruz.
            try:
                # Toplamı DecimalField'a uygun hale getiriyoruz
                order.paid_amount = Decimal(str(cart_total))
            except Exception:
                 # Eğer hesaplama sonucu sorunlu bir None veya boşluk gelirse 0 atarız.
                order.paid_amount = Decimal('0.00')

            if request.user.is_authenticated:
                order.user = request.user#??????????????????????????????????????????????????????????????????????????????????????????????????????????????????
            order.save() # Şimdi paid_amount dolu olduğu için hata vermeyecektir.
            
            # ... (OrderItem oluşturma ve sepet temizleme devam ediyor)
            for cart_item in cart.items.all():
                OrderItem.objects.create(
                    order=order,
                    product=cart_item.product,
                    quantity=cart_item.quantity,
                    price=cart_item.product.price
                )

            cart.items.all().delete() 
            
            messages.success(request, 'Siparişiniz başarıyla alındı ve kaydedildi.')
            return redirect('orders_list')
        else:
            messages.error(request, 'Bilgilerinizi kontrol edin. Form geçerli değil.')
    else:
        form = OrderForm()
        
    context = {
        'cart': cart, 
        'form': form,
        'cart_total': cart_total,
    }
    return render(request, 'eshop/checkout.html', context)



def checkoutk(request):
    try:
        # Sepeti al
        cart = Cart.objects.get(session_key=request.session.session_key)
    except Cart.DoesNotExist:
        messages.error(request, 'Sepet bulunamadı.... Lütfen tekrar ürün ekleyiniz')
        return redirect('cart_detail')
    
    # *** Değişiklik Yapılan Kısım: Var olan metodu çağırıyoruz ***
    cart_total = cart.get_total_cost() 
    # ************************************************

    if request.method == 'POST':
        form = OrderForm(request.POST) 
        if form.is_valid(): 
            order = form.save(commit=False)
            order.cart = cart
            # Hesaplanan toplamı kullan
            order.paid_ammount = cart_total 
            order.save()

            for cart_item in cart.items.all():
                OrderItem.objects.create(
                    order=order,
                    product=cart_item.product,
                    quantity=cart_item.quantity,
                    price=cart_item.product.price
                )
            messages.success(request,'Siparişin başarıyla alındı.')
            return redirect('orders_list')
        else:
            messages.error(request, 'Bir hata oluştu, lütfen tekrar deneyin.')
    else:
        form = OrderForm()
        
    # *** cart_total'ı context'e ekle ***
    context = {
        'cart': cart, 
        'form': form,
        'cart_total': cart_total, # Template'e gönderiliyor
    }
    return render(request, 'eshop/checkout.html', context)


@login_required
def orders_list(request):
   # KESİNLİKLE DOĞRU OLAN YOL: Sadece giriş yapmış kullanıcıya ait siparişleri çek.
    orders = Order.objects.filter(user=request.user).prefetch_related('items__product')

    # Not: Eğer bir sipariş vermediyseniz ve bu filtreleme sonucu boş dönüyorsa, 
    # veritabanına atadığınız eski siparişlerin user alanı doğru atanmamış olabilir.
    
    return render(request, 'eshop/orders_list.html', {'orders': orders})

def register(request):
    form=CustomUserCreationForm(request.POST)
    if form.is_valid():
        user=form.save()
        username=form.cleaned_data.get('username')
        password=form.cleaned_data.get('password1')
        user=authenticate(username=username,password=password)
        if user is not None:
            auth_login(request,user)
            messages.success(request, f'hoşgeldin {username} kişisi..')
            return redirect('product_list')
    else:
        form=CustomUserCreationForm()
        return render(request,'eshop/register.html',{'form':form})    
    
def login_view(request):
    if request.method =='POST':
        form=AuthenticationForm(request,data=request.POST)
        
        if form.is_valid():
            # Başarılı Giriş Akışı
            user=form.get_user()
            auth_login(request,user)
            username=user.username
            messages.success(request,f'Şuanda giriş yaptınız {username} adlı kullanıcı')
            return redirect('product_list') # 1. Başarılı return (Doğru)
        
        else:
            # Başarısız Giriş Akışı
            messages.error(request,'Geçersiz kullanıcı adı ya da şifre.') 
            return render(request, 'eshop/login.html', {'form': form})
    else:
        # GET Akışı
        form=AuthenticationForm()
        return render(request,'eshop/login.html',{'form':form}) # 3. GET return (Doğru)


@login_required  
def logout_view(request):
    logout(request)
    messages.info(request,"you have been logged out.")
    return redirect('product_list')