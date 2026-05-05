from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import ListView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth import login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import MenuItem, Category, Order, OrderItem, Cart, CartItem

def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('home')
    else:
        form = AuthenticationForm()
    return render(request, 'sushi_bar_app/login.html', {'form': form})

def logout_view(request):
    logout(request)
    return redirect('home')

def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            Cart.objects.create(user=user)
            login(request, user)
            return redirect('home')
    else:
        form = UserCreationForm()
    return render(request, 'sushi_bar_app/register.html', {'form': form})

class MenuItemListView(ListView):
    model = MenuItem
    template_name = 'sushi_bar_app/menuitem_list.html'
    context_object_name = 'items'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.prefetch_related('menu_items').all()
        return context

@login_required(login_url='/login/')
def add_to_cart(request, pk):
    menuitem = get_object_or_404(MenuItem, pk=pk)
    cart, created = Cart.objects.get_or_create(user=request.user)
    cart_item, created = CartItem.objects.get_or_create(cart=cart, menuitem=menuitem)
    if not created:
        cart_item.quantity += 1
    cart_item.save()
    messages.success(request, f'{menuitem.name} добавлен в корзину!')
    return redirect('home')

@login_required(login_url='/login/')
def cart_view(request):
    cart, created = Cart.objects.get_or_create(user=request.user)
    return render(request, 'sushi_bar_app/cart.html', {'cart': cart})

@login_required(login_url='/login/')
def update_cart_item(request, pk):
    if request.method == 'POST':
        cart_item = get_object_or_404(CartItem, pk=pk, cart__user=request.user)
        quantity = int(request.POST.get('quantity', 1))
        if quantity > 0:
            cart_item.quantity = quantity
            cart_item.save()
        else:
            cart_item.delete()
    return redirect('cart')

@login_required(login_url='/login/')
def remove_from_cart(request, pk):
    cart_item = get_object_or_404(CartItem, pk=pk, cart__user=request.user)
    cart_item.delete()
    return redirect('cart')

@login_required(login_url='/login/')
def checkout(request):
    cart = get_object_or_404(Cart, user=request.user)
    if cart.items.count() == 0:
        messages.error(request, 'Корзина пуста!')
        return redirect('cart')
    
    if request.method == 'POST':
        phone = request.POST.get('phone', '')
        address = request.POST.get('address', '')
        
        order = Order.objects.create(
            user=request.user,
            customer_name=request.user.get_full_name() or request.user.username,
            customer_phone=phone,
            customer_address=address
        )
        
        for cart_item in cart.items.all():
            OrderItem.objects.create(
                order=order,
                menuitem=cart_item.menuitem,
                quantity=cart_item.quantity
            )
        
        cart.items.all().delete()
        messages.success(request, f'Заказ #{order.id} успешно оформлен!')
        return redirect('order-history')
    
    return render(request, 'sushi_bar_app/checkout.html', {'cart': cart})

class OrderHistoryView(LoginRequiredMixin, ListView):
    model = Order
    template_name = 'sushi_bar_app/order_history.html'
    context_object_name = 'orders'
    login_url = '/login/'
    
    def get_queryset(self):
        # Оптимизированный запрос
        return Order.objects.filter(
            user=self.request.user
        ).prefetch_related(
            'items__menuitem'
        ).order_by('-order_date')[:20]  # Ограничиваем 20 заказами
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Быстрый подсчёт суммы
        orders = context['orders']
        total = 0
        for order in orders:
            for item in order.items.all():
                total += item.menuitem.price * item.quantity
        context['total_spent'] = total
        context['orders_count'] = len(orders)
        return context
