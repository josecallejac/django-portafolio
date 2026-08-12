from django import forms


class ContactForm(forms.Form):
    name = forms.CharField(
        label="Nombre",
        max_length=100,
        widget=forms.TextInput(
            attrs={"class": "form-control", "placeholder": " ", "aria-describedby": "error-id_name"}
        ),
    )
    email = forms.EmailField(
        label="Email",
        widget=forms.EmailInput(
            attrs={"class": "form-control", "placeholder": " ", "aria-describedby": "error-id_email"}
        ),
    )
    message = forms.CharField(
        label="Mensaje",
        max_length=2000,
        widget=forms.Textarea(
            attrs={"class": "form-control", "rows": 4, "placeholder": " ", "aria-describedby": "error-id_message"}
        ),
    )
