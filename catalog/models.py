import os
from decimal import Decimal

from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from PIL import Image


class Role(models.Model):
    role_name = models.CharField(max_length=50, unique=True, verbose_name="Роль")

    class Meta:
        db_table = "roles"
        verbose_name = "Роль"
        verbose_name_plural = "Роли"

    def __str__(self):
        return self.role_name


class AppUserManager(BaseUserManager):
    def create_user(self, login, password=None, **extra_fields):
        if not login:
            raise ValueError("Логин обязателен")

        role = extra_fields.pop("role", None)
        if role is None:
            role_name = "Администратор" if extra_fields.get("is_superuser") else "Гость"
            role, _ = Role.objects.get_or_create(role_name=role_name)

        extra_fields.setdefault("full_name", login)
        user = self.model(login=self.normalize_email(login), role=role, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, login, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)

        if extra_fields.get("is_staff") is not True:
            raise ValueError("Суперпользователь должен иметь is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Суперпользователь должен иметь is_superuser=True.")

        return self.create_user(login, password, **extra_fields)


class AppUser(AbstractBaseUser, PermissionsMixin):
    full_name = models.CharField(max_length=150, verbose_name="ФИО")
    login = models.CharField(max_length=100, unique=True, verbose_name="Логин")
    role = models.ForeignKey(
        Role,
        on_delete=models.RESTRICT,
        related_name="users",
        verbose_name="Роль",
    )
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)

    objects = AppUserManager()

    USERNAME_FIELD = "login"
    REQUIRED_FIELDS = ["full_name"]

    class Meta:
        db_table = "users"
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"

    def __str__(self):
        return self.full_name


class Supplier(models.Model):
    supplier_name = models.CharField(max_length=150, unique=True, verbose_name="Поставщик")

    class Meta:
        db_table = "suppliers"
        verbose_name = "Поставщик"
        verbose_name_plural = "Поставщики"

    def __str__(self):
        return self.supplier_name


class Manufacturer(models.Model):
    manufacturer_name = models.CharField(
        max_length=150,
        unique=True,
        verbose_name="Производитель",
    )

    class Meta:
        db_table = "manufacturers"
        verbose_name = "Производитель"
        verbose_name_plural = "Производители"

    def __str__(self):
        return self.manufacturer_name


class Category(models.Model):
    category_name = models.CharField(max_length=100, unique=True, verbose_name="Категория")

    class Meta:
        db_table = "categories"
        verbose_name = "Категория"
        verbose_name_plural = "Категории"

    def __str__(self):
        return self.category_name


class Product(models.Model):
    article = models.CharField(max_length=20, unique=True, verbose_name="Артикул")
    name = models.CharField(max_length=200, verbose_name="Наименование")
    unit = models.CharField(max_length=20, default="шт.", verbose_name="Единица измерения")
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0"))],
        verbose_name="Цена",
    )
    supplier = models.ForeignKey(Supplier, on_delete=models.RESTRICT, verbose_name="Поставщик")
    manufacturer = models.ForeignKey(
        Manufacturer,
        on_delete=models.RESTRICT,
        verbose_name="Производитель",
    )
    category = models.ForeignKey(Category, on_delete=models.RESTRICT, verbose_name="Категория")
    discount = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(Decimal("0")), MaxValueValidator(Decimal("100"))],
        verbose_name="Скидка (%)",
    )
    description = models.TextField(blank=True, null=True, verbose_name="Описание")
    image = models.ImageField(
        upload_to="products/",
        blank=True,
        null=True,
        verbose_name="Фото",
    )

    class Meta:
        db_table = "products"
        verbose_name = "Товар"
        verbose_name_plural = "Товары"

    def __str__(self):
        return f"{self.name} ({self.article})"

    def save(self, *args, **kwargs):
        if self.pk:
            try:
                old_product = Product.objects.get(pk=self.pk)
            except Product.DoesNotExist:
                old_product = None

            if old_product and old_product.image and old_product.image != self.image:
                old_path = old_product.image.path
                if os.path.isfile(old_path):
                    os.remove(old_path)

        super().save(*args, **kwargs)

        if self.image and os.path.exists(self.image.path):
            with Image.open(self.image.path) as img:
                target_size = (300, 200)
                if img.size != target_size:
                    img = img.resize(target_size, Image.Resampling.LANCZOS)
                    img.save(self.image.path)

    def delete(self, *args, **kwargs):
        if self.image and os.path.isfile(self.image.path):
            os.remove(self.image.path)
        super().delete(*args, **kwargs)


class Size(models.Model):
    size_value = models.CharField(max_length=10, unique=True, verbose_name="Размер")

    class Meta:
        db_table = "sizes"
        verbose_name = "Размер"
        verbose_name_plural = "Размеры"

    def __str__(self):
        return self.size_value


class ProductStock(models.Model):
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="stock_entries",
        verbose_name="Товар",
    )
    size = models.ForeignKey(Size, on_delete=models.RESTRICT, verbose_name="Размер")
    quantity = models.IntegerField(
        default=0,
        validators=[MinValueValidator(0)],
        verbose_name="Количество",
    )

    class Meta:
        db_table = "product_stock"
        unique_together = ("product", "size")
        verbose_name = "Остаток товара"
        verbose_name_plural = "Остатки товаров"

    def __str__(self):
        return f"{self.product} / {self.size}: {self.quantity}"


class PickupPoint(models.Model):
    postal_code = models.CharField(max_length=10, verbose_name="Индекс")
    city = models.CharField(max_length=100, verbose_name="Город")
    street = models.CharField(max_length=200, verbose_name="Улица")
    building = models.CharField(max_length=20, blank=True, null=True, verbose_name="Дом")

    class Meta:
        db_table = "pickup_points"
        verbose_name = "Пункт выдачи"
        verbose_name_plural = "Пункты выдачи"

    def __str__(self):
        building = f", д. {self.building}" if self.building else ""
        return f"{self.city}, ул. {self.street}{building}"


class Order(models.Model):
    STATUS_NEW = "Новый"
    STATUS_PROCESSING = "В обработке"
    STATUS_DONE = "Завершен"
    STATUS_CANCELLED = "Отменен"

    STATUS_CHOICES = [
        (STATUS_NEW, STATUS_NEW),
        (STATUS_PROCESSING, STATUS_PROCESSING),
        (STATUS_DONE, STATUS_DONE),
        (STATUS_CANCELLED, STATUS_CANCELLED),
    ]

    user = models.ForeignKey(
        AppUser,
        on_delete=models.RESTRICT,
        related_name="orders",
        verbose_name="Клиент",
    )
    point = models.ForeignKey(PickupPoint, on_delete=models.RESTRICT, verbose_name="Пункт выдачи")
    order_date = models.DateField(verbose_name="Дата заказа")
    delivery_date = models.DateField(blank=True, null=True, verbose_name="Дата доставки")
    pickup_code = models.CharField(max_length=10, blank=True, null=True, verbose_name="Код выдачи")
    status = models.CharField(
        max_length=50,
        choices=STATUS_CHOICES,
        default=STATUS_NEW,
        verbose_name="Статус",
    )

    class Meta:
        db_table = "orders"
        verbose_name = "Заказ"
        verbose_name_plural = "Заказы"

    def __str__(self):
        return f"Заказ #{self.pk}"


class OrderItem(models.Model):
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name="items",
        verbose_name="Заказ",
    )
    product = models.ForeignKey(Product, on_delete=models.RESTRICT, verbose_name="Товар")
    size = models.ForeignKey(Size, on_delete=models.RESTRICT, verbose_name="Размер")
    quantity = models.IntegerField(validators=[MinValueValidator(1)], verbose_name="Количество")

    class Meta:
        db_table = "order_items"
        verbose_name = "Состав заказа"
        verbose_name_plural = "Состав заказов"

    def __str__(self):
        return f"{self.product} x {self.quantity}"
