from django.urls import reverse_lazy
from django.views.generic import CreateView

from .forms import ReaderRegistrationForm


class ReaderRegistrationView(CreateView):
    form_class = ReaderRegistrationForm
    template_name = "members/register.html"
    success_url = reverse_lazy("members:login")
