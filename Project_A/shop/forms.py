from django import forms
from django.utils.translation import gettext_lazy as _


class CheckoutForm(forms.Form):
    recipient = forms.CharField(label=_("Recipient"), max_length=120)
    email = forms.EmailField(label=_("Email"))
