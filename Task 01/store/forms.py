from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Order


class RegisterForm(UserCreationForm):
    """Django's built-in signup form, plus a required email field."""

    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        if commit:
            user.save()
        return user


class CheckoutForm(forms.ModelForm):
    """Delivery details. It is built from the Order model fields."""

    class Meta:
        model = Order
        fields = ("full_name", "phone", "address", "city", "pincode")
        widgets = {"address": forms.Textarea(attrs={"rows": 3})}
