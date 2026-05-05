from django.db import models
from django.contrib.auth.models import User

class MenuItem(models.Model):
    name = models.CharField(max_length=100, verbose_name="Название")
    description = models.TextField(verbose_name="Описание", blank=True)
    price = models.IntegerField(verbose_name="Цена")
    created_date = models.DateField(auto_now_add=True, verbose_name="Дата")
    image = models.CharField(max_length=10, default='🍣', verbose_name="Эмодзи")
    
    def __str__(self):
        return self.name

class Category(models.Model):
    name = models.CharField(max_length=200, verbose_name="Название")
    discount = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name="Скидка")
    menu_items = models.ManyToManyField(MenuItem, related_name='categories', verbose_name="Блюда", blank=True)
    
    def __str__(self):
        return self.name

class Cart(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='cart', verbose_name="Пользователь")
    
    def total_price(self):
        return sum(item.item_price() for item in self.items.all())
    
    def items_count(self):
        return self.items.count()
    
    def __str__(self):
        return f"Корзина {self.user.username}"

class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items', verbose_name="Корзина")
    menuitem = models.ForeignKey(MenuItem, on_delete=models.CASCADE, verbose_name="Блюдо")
    quantity = models.IntegerField(default=1, verbose_name="Количество")
    
    def item_price(self):
        return self.menuitem.price * self.quantity
    
    def __str__(self):
        return f"{self.menuitem.name} x{self.quantity}"

class Order(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Клиент", related_name='orders')
    customer_name = models.CharField(max_length=50, verbose_name="Имя")
    customer_phone = models.CharField(max_length=20, verbose_name="Телефон", blank=True)
    customer_address = models.TextField(verbose_name="Адрес доставки", blank=True)
    order_date = models.DateTimeField(auto_now_add=True, verbose_name="Дата заказа")
    status = models.CharField(max_length=20, default='Новый', verbose_name="Статус",
                              choices=[('Новый', 'Новый'), ('Готовится', 'Готовится'),
                                       ('Доставляется', 'Доставляется'), ('Выполнен', 'Выполнен')])
    
    def total_price(self):
        return sum(item.item_price() for item in self.items.all())
    
    def __str__(self):
        return f"Заказ #{self.id} - {self.customer_name}"

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items', verbose_name="Заказ")
    menuitem = models.ForeignKey(MenuItem, on_delete=models.CASCADE, verbose_name="Блюдо")
    quantity = models.IntegerField(default=1, verbose_name="Кол-во")
    
    def item_price(self):
        return self.menuitem.price * self.quantity
    
    def __str__(self):
        return f"{self.menuitem.name} x{self.quantity}"
