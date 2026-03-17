from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from .models import Product, Order, OrderItem
import json

def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('explore')
        else:
            messages.error(request, 'Invalid username or password')
    return render(request, 'login.html')

def logout_view(request):
    logout(request)
    return redirect('login')

def explore(request):
    category = request.GET.get('category')
    products = Product.objects.all()
    if category:
        products = products.filter(category=category)
    return render(request, 'explore.html', {'products': products, 'current_category': category})
def cart_view(request):
    cart = request.session.get('cart', {})
    cart_items = []
    total = 0
    for product_id, item in cart.items():
        product = Product.objects.get(id=product_id)
        subtotal = product.price * item['quantity']
        total += subtotal
        cart_items.append({
            'product': product,
            'quantity': item['quantity'],
            'subtotal': subtotal
        })
    return render(request, 'cart.html', {'cart_items': cart_items, 'total': total})

def add_to_cart(request):
    if request.method == 'POST':
        product_id = str(request.POST.get('product_id'))
        quantity = int(request.POST.get('quantity', 1))
        cart = request.session.get('cart', {})
        if product_id in cart:
            cart[product_id]['quantity'] += quantity
        else:
            cart[product_id] = {'quantity': quantity}
        request.session['cart'] = cart
        return JsonResponse({'status': 'ok', 'cart_count': sum(v['quantity'] for v in cart.values())})

def update_cart(request):
    if request.method == 'POST':
        product_id = str(request.POST.get('product_id'))
        quantity = int(request.POST.get('quantity'))
        cart = request.session.get('cart', {})
        if quantity <= 0:
            cart.pop(product_id, None)
        else:
            cart[product_id] = {'quantity': quantity}
        request.session['cart'] = cart
        return JsonResponse({'status': 'ok'})
    
import time

def checkout(request):
    if not request.user.is_authenticated:
        return redirect('login')
    cart = request.session.get('cart', {})
    if not cart:
        return redirect('explore')

    if request.method == 'POST':
        # Get payment details from form
        payment_method = request.POST.get('payment_method')
        upi_id = request.POST.get('upi_id', '')
        transaction_id = request.POST.get('transaction_id', '')  # could generate later
        card_last4 = request.POST.get('card_last4', '')

        order = Order.objects.create(
            user=request.user,
            payment_method=payment_method,
            upi_id=upi_id,
            card_last4=card_last4,
            transaction_id=transaction_id or f"TXN{int(time.time())}"  # simple mock
        )
        for product_id, item in cart.items():
            product = Product.objects.get(id=product_id)
            OrderItem.objects.create(
                order=order,
                product=product,
                quantity=item['quantity'],
                price=product.price
            )
        # clear cart
        request.session['cart'] = {}
        messages.success(request, 'Order placed successfully!')
        return redirect('settings')
    else:
        # Show checkout form with cart summary
        cart = request.session.get('cart', {})
        cart_items = []
        total = 0
        for product_id, item in cart.items():
            product = Product.objects.get(id=product_id)
            subtotal = product.price * item['quantity']
            total += subtotal
            cart_items.append({
                'product': product,
                'quantity': item['quantity'],
                'subtotal': subtotal
            })
        return render(request, 'checkout.html', {'cart_items': cart_items, 'total': total})

@login_required
def settings_view(request):
    user = request.user
    orders = user.orders.all().order_by('-created_at')
    return render(request, 'settings.html', {'user': user, 'orders': orders})

from django.shortcuts import render, redirect
from .forms import UserRegistrationForm
from django.contrib import messages

def register(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            form.save()
            username = form.cleaned_data.get('username')
            messages.success(request, f'Account created for {username}! You can now log in.')
            return redirect('login')
    else:
        form = UserRegistrationForm()
    return render(request, 'register.html', {'form': form})
from .models import Store, StoreProduct

def store_list(request):
    stores = Store.objects.all()
    return render(request, 'stores.html', {'stores': stores})

def store_detail(request, store_id):
    store = Store.objects.get(id=store_id)
    products = store.store_products.all()  # through StoreProduct
    return render(request, 'store_detail.html', {'store': store, 'products': products})
def homepage(request):
    return render(request, 'homepage.html')
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from .forms import ProfileEditForm
from .models import Order

@login_required
def settings_view(request):
    user = request.user
    if request.method == 'POST':
        form = ProfileEditForm(request.POST, instance=user.profile, user=user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully.')
            return redirect('settings')
    else:
        form = ProfileEditForm(instance=user.profile, user=user)

    orders = user.orders.all().order_by('-created_at')
    return render(request, 'settings.html', {
        'user': user,
        'orders': orders,
        'form': form
    })