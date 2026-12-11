from django.contrib.auth.forms import UserCreationForm

from .models import Reader


class ReaderRegistrationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = Reader
        fields = ("username", "email", "phone", "preferred_language")
