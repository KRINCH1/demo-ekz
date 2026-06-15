from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q, Sum, Value
from django.db.models.functions import Coalesce
from django.shortcuts import get_object_or_404, redirect, render

from .forms import ProductForm
from .models import Category, Order, OrderItem, Product, ProductStock, Size, Supplier


ROLE_ADMIN = "Администратор"
ROLE_MANAGER = "Менеджер"
ROLE_CLIENT = "Авторизованный клиент"
ROLE_GUEST = "Гость"


def get_user_role(user):
    if not user or not user.is_authenticated:
        return ROLE_GUEST
    return getattr(user.role, "role_name", ROLE_GUEST)


def login_view(request):
    if request.method == "POST":
        if request.POST.get("action") == "guest":
            request.session["is_guest"] = True
            return redirect("product_list")

        user = authenticate(
            request,
            username=request.POST.get("login"),
            password=request.POST.get("password"),
        )
        if user:
            login(request, user)
            request.session["is_guest"] = False
            return redirect("product_list")

        messages.error(request, "Неверный логин или пароль")

    return render(request, "catalog/login.html", {"title": "Авторизация"})


def logout_view(request):
    logout(request)
    request.session.flush()
    return redirect("login")


def product_list_view(request):
    role = get_user_role(request.user)
    is_guest = not request.user.is_authenticated
    products_qs = (
        Product.objects.select_related("supplier", "manufacturer", "category")
        .prefetch_related("stock_entries")
        .annotate(total_stock=Coalesce(Sum("stock_entries__quantity"), Value(0)))
    )

    search_query = request.GET.get("search", "").strip()
    filter_category = request.GET.get("category", "").strip()
    filter_supplier = request.GET.get("supplier", "").strip()
    sort_by = request.GET.get("sort", "name")

    if role in (ROLE_MANAGER, ROLE_ADMIN):
        if search_query:
            products_qs = products_qs.filter(
                Q(name__icontains=search_query)
                | Q(article__icontains=search_query)
                | Q(description__icontains=search_query)
                | Q(category__category_name__icontains=search_query)
                | Q(manufacturer__manufacturer_name__icontains=search_query)
                | Q(supplier__supplier_name__icontains=search_query)
            )
        if filter_category:
            products_qs = products_qs.filter(category_id=filter_category)
        if filter_supplier:
            products_qs = products_qs.filter(supplier_id=filter_supplier)

        sort_options = {
            "name": "name",
            "price_asc": "price",
            "price_desc": "-price",
            "discount": "-discount",
            "quantity_asc": "total_stock",
            "quantity_desc": "-total_stock",
        }
        products_qs = products_qs.order_by(sort_options.get(sort_by, "name"))
    else:
        products_qs = products_qs.order_by("name")

    paginator = Paginator(products_qs, 10)
    page_obj = paginator.get_page(request.GET.get("page", 1))

    context = {
        "title": "Список товаров - Магазин обуви",
        "page_obj": page_obj,
        "role": role,
        "is_guest": is_guest,
        "search_query": search_query,
        "filter_category": filter_category,
        "filter_supplier": filter_supplier,
        "sort_by": sort_by,
        "categories": Category.objects.all(),
        "suppliers": Supplier.objects.all(),
    }

    if request.GET.get("ajax") == "1":
        return render(request, "catalog/_product_list_partial.html", context)

    return render(request, "catalog/product_list.html", context)


@login_required
def product_add_view(request):
    if get_user_role(request.user) != ROLE_ADMIN:
        messages.error(request, "Добавлять товары может только администратор.")
        return redirect("product_list")

    form = ProductForm(request.POST or None, request.FILES or None)
    last_product = Product.objects.order_by("-id").first()
    next_id = (last_product.id + 1) if last_product else 1

    if request.method == "POST" and form.is_valid():
        product = form.save()
        size = Size.objects.first()
        if size:
            ProductStock.objects.create(
                product=product,
                size=size,
                quantity=form.cleaned_data["quantity"],
            )
        messages.success(request, "Товар добавлен в базу данных.")
        return redirect("product_list")

    return render(
        request,
        "catalog/product_form.html",
        {"form": form, "title": "Добавить товар", "is_edit": False, "next_id": next_id},
    )


@login_required
def product_edit_view(request, product_id):
    if get_user_role(request.user) != ROLE_ADMIN:
        messages.error(request, "Редактировать товары может только администратор.")
        return redirect("product_list")

    product = get_object_or_404(Product, pk=product_id)
    total_stock = sum(stock.quantity for stock in product.stock_entries.all())
    form = ProductForm(
        request.POST or None,
        request.FILES or None,
        instance=product,
        initial={"quantity": total_stock},
    )

    if request.method == "POST" and form.is_valid():
        product = form.save()
        stock_entry = product.stock_entries.first()
        if stock_entry:
            stock_entry.quantity = form.cleaned_data["quantity"]
            stock_entry.save()
        else:
            size = Size.objects.first()
            if size:
                ProductStock.objects.create(
                    product=product,
                    size=size,
                    quantity=form.cleaned_data["quantity"],
                )
        messages.success(request, "Данные товара обновлены.")
        return redirect("product_list")

    return render(
        request,
        "catalog/product_form.html",
        {
            "form": form,
            "title": "Редактировать товар",
            "is_edit": True,
            "product": product,
        },
    )


@login_required
def product_delete_view(request, product_id):
    if get_user_role(request.user) != ROLE_ADMIN:
        messages.error(request, "Удалять товары может только администратор.")
        return redirect("product_list")

    product = get_object_or_404(Product, pk=product_id)
    is_in_orders = OrderItem.objects.filter(product=product).exists()

    if request.method == "POST":
        if is_in_orders:
            messages.error(
                request,
                "Товар уже привязан к заказам. Установите количество на складе равным 0.",
            )
            return redirect("product_list")

        product.delete()
        messages.success(request, "Товар удален из базы данных.")
        return redirect("product_list")

    return render(
        request,
        "catalog/product_confirm_delete.html",
        {"product": product, "title": "Удаление товара", "is_in_orders": is_in_orders},
    )


@login_required
def order_list_view(request):
    if get_user_role(request.user) not in (ROLE_MANAGER, ROLE_ADMIN):
        messages.error(request, "Список заказов доступен менеджеру и администратору.")
        return redirect("product_list")

    orders = Order.objects.select_related("user", "point").prefetch_related("items").order_by("-id")
    return render(request, "catalog/order_list.html", {"orders": orders, "title": "Заказы"})
