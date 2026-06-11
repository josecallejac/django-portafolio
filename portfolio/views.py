from django.conf import settings
from django.contrib import messages
from django.core.mail import send_mail
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST

from .forms import ContactForm
from .models import Project


# Tecnologías mostradas en la sección Skills del home.
SKILLS = [
    {"name": "HTML5", "icon": "fa-brands fa-html5"},
    {"name": "CSS3", "icon": "fa-brands fa-css3-alt"},
    {"name": "JavaScript", "icon": "fa-brands fa-js"},
    {"name": "Angular", "icon": "fa-brands fa-angular"},
    {"name": "PHP", "icon": "fa-brands fa-php"},
    {"name": "Symfony", "icon": "fa-brands fa-symfony"},
    {"name": "Python", "icon": "fa-brands fa-python"},
    {"name": "Django", "icon": "fa-solid fa-code"},
    {"name": "SQL", "icon": "fa-solid fa-database"},
    {"name": "Bootstrap", "icon": "fa-brands fa-bootstrap"},
    {"name": "Git", "icon": "fa-brands fa-git-alt"},
    {"name": "Docker", "icon": "fa-brands fa-docker"},
]


@never_cache
def home(request):
    projects = Project.objects.all()
    return render(
        request,
        "home.html",
        {"projects": projects, "skills": SKILLS, "contact_form": ContactForm()},
    )


def project_detail(request, pk):
    project = get_object_or_404(Project, pk=pk)
    return render(request, "project_detail.html", {"project": project})


@require_POST
def contact(request):
    form = ContactForm(request.POST)
    if form.is_valid():
        name = form.cleaned_data["name"]
        email = form.cleaned_data["email"]
        message = form.cleaned_data["message"]
        send_mail(
            subject=f"[Portafolio] Mensaje de {name}",
            message=f"Nombre: {name}\nEmail: {email}\n\n{message}",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[settings.CONTACT_EMAIL],
            fail_silently=False,
        )
        messages.success(request, "¡Gracias por tu mensaje! Te responderé pronto.")
    else:
        messages.error(request, "Revisa los campos del formulario e inténtalo de nuevo.")
    return redirect(reverse("home") + "#contacto")
