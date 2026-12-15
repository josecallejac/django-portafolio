from django import forms

from .data import SERVICE_OPTIONS


class ServiceInquiryForm(forms.Form):
    name = forms.CharField(
        label="Nombre",
        max_length=100,
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "autocomplete": "name",
                "placeholder": "Tu nombre",
            }
        ),
    )
    business = forms.CharField(
        label="Empresa o negocio",
        max_length=150,
        required=False,
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "autocomplete": "organization",
                "placeholder": "Opcional",
            }
        ),
    )
    email = forms.EmailField(
        label="Email",
        widget=forms.EmailInput(
            attrs={
                "class": "form-control",
                "autocomplete": "email",
                "placeholder": "nombre@empresa.cl",
            }
        ),
    )
    service = forms.ChoiceField(
        label="Qué necesitas",
        choices=(("", "Selecciona una opción"), *SERVICE_OPTIONS),
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    idea = forms.CharField(
        label="Cuéntame brevemente tu idea",
        max_length=3000,
        widget=forms.Textarea(
            attrs={
                "class": "form-control",
                "rows": 5,
                "placeholder": "Qué necesitas resolver, para quién y cualquier detalle que ayude a entender tu proyecto.",
            }
        ),
    )
