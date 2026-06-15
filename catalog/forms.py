from django import forms

from .models import Order, Product


class ProductForm(forms.ModelForm):
    quantity = forms.IntegerField(
        min_value=0,
        label="Количество на складе",
        initial=0,
        widget=forms.NumberInput(attrs={"class": "form-control"}),
    )
    price = forms.DecimalField(
        min_value=0,
        decimal_places=2,
        max_digits=10,
        label="Цена",
        widget=forms.NumberInput(attrs={"class": "form-control", "step": "0.01"}),
    )
    discount = forms.DecimalField(
        min_value=0,
        max_value=100,
        decimal_places=2,
        max_digits=5,
        label="Скидка (%)",
        initial=0,
        widget=forms.NumberInput(attrs={"class": "form-control", "step": "0.01"}),
    )

    class Meta:
        model = Product
        fields = [
            "image",
            "name",
            "category",
            "description",
            "manufacturer",
            "supplier",
            "price",
            "unit",
            "discount",
            "article",
        ]
        widgets = {
            "article": forms.TextInput(attrs={"class": "form-control"}),
            "name": forms.TextInput(attrs={"class": "form-control"}),
            "unit": forms.TextInput(attrs={"class": "form-control"}),
            "supplier": forms.Select(attrs={"class": "form-select"}),
            "manufacturer": forms.Select(attrs={"class": "form-select"}),
            "category": forms.Select(attrs={"class": "form-select"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "image": forms.ClearableFileInput(attrs={"class": "form-control"}),
        }


class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = "__all__"
        widgets = {
            "user": forms.Select(attrs={"class": "form-select"}),
            "point": forms.Select(attrs={"class": "form-select"}),
            "order_date": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "delivery_date": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "pickup_code": forms.TextInput(attrs={"class": "form-control"}),
            "status": forms.Select(attrs={"class": "form-select"}),
        }
