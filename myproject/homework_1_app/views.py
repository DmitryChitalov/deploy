from django.shortcuts import render
from django.http import HttpResponse
import logging
from .models import User, Order, Product
from datetime import datetime, timedelta
from django.core.files.storage import FileSystemStorage
from .forms import ProductForm, ChoiceProductById, ChoiceProductByClientBydays
from django.shortcuts import render, get_object_or_404, redirect



def index(request):
    return render(request, 'homework_1_app/index.html')


# вывод всех товаров
def products(request):
    products = Product.objects.all()
    return render(request, 'homework_1_app/products.html', {'products': products})


# вывод списка всех клиентов
def users(request):
    users = User.objects.all()
    return render(request, 'homework_1_app/users.html', {'users': users})


# вывод заказа по  id
def order(request, id_order: int):
    order = Order.objects.get(pk=id_order)
    context = {
        'order': order
    }
    return render(request, 'homework_1_app/order.html', context=context)


# # вывод списка заказов
def orders(request):
    orders = Order.objects.all()

    context = {
        'orders': orders
    }
    return render(request, 'homework_1_app/orders.html', context=context)
#
#
def user_orders(request, user_id: int):
    products = {}

    user = User.objects.filter(pk=user_id).first()
    orders = Order.objects.filter(customer=user).all()

    for order in orders:
        products[order.id] = str(order.products.all()).replace('<QuerySet [<', '').replace('>]>', '').split('>, <')

    return render(request, 'homework_1_app/user_orders.html', {'user': user, 'orders': orders, 'products': products})

#
def product(request, id_product: int):
    product = Product.objects.filter(pk=id_product).first()
    context = {
        "product": product

    }
    return render(request, "homework_1_app/product.html", context=context)

#
def user_products_sorted(request, user_id: int, days: int):
    products = []
    product_set = []
    now = datetime.now()
    before = now - timedelta(days=days)
    user = User.objects.filter(pk=user_id).first()
    orders = Order.objects.filter(customer=user, date_ordered__range=(before, now)).all()
    for order in orders:
        products = order.products.all()
        for product in products:
            if product not in product_set:
                product_set.append(product)

    return render(request, 'homework_1_app/user_all_products.html',{'user': user, 'product_set': product_set, 'days': days})


# представление для ввода данных о продукте через форму и сохранение изображения продукта на сервер
def product_form(request, id_product: int):
    product = get_object_or_404(Product, pk=id_product)
    if request.method == "POST":
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product.name = request.POST["name"]
            product.description = request.POST["description"]
            product.price = request.POST["price"]
            product.stock = request.POST["stock"]
            image = form.cleaned_data['image']
            fs = FileSystemStorage()
            fs.save(image.name, image)                                 #сохранение image на сервер
            if "image" in request.FILES:
                product.image_product = request.FILES["image"]  # запись Image в переменную БД
            product.save()
            return redirect("product", id_product=product.id)
    else:
        form = ProductForm()

    context = {
        "form": form,
        "product": product,
    }
    return render(request, "homework_1_app/product_form.html", context=context)