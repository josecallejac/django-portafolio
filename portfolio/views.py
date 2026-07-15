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
    {"name": "HTML5", "icon": "fa-brands fa-html5", "category": "frontend", "level": "+4 años",
     "blurb": "Maquetación semántica y accesible"},
    {"name": "CSS3", "icon": "fa-brands fa-css3-alt", "category": "frontend", "level": "+4 años",
     "blurb": "Layouts responsive y animaciones"},
    {"name": "JavaScript", "icon": "fa-brands fa-js", "category": "frontend", "level": "+4 años",
     "blurb": "Interactividad y consumo de APIs"},
    {"name": "Angular", "icon": "fa-brands fa-angular", "category": "frontend", "level": "+2 años",
     "blurb": "SPAs con componentes y servicios"},
    {"name": "Bootstrap", "icon": "fa-brands fa-bootstrap", "category": "frontend", "level": "+3 años",
     "blurb": "Prototipado rápido de interfaces"},
    {"name": "PHP", "icon": "fa-brands fa-php", "category": "backend", "level": "+3 años",
     "blurb": "Lógica de negocio del lado servidor"},
    {"name": "Symfony", "icon": "fa-brands fa-symfony", "category": "backend", "level": "+2 años",
     "blurb": "Aplicaciones robustas y mantenibles"},
    {"name": "Python", "icon": "fa-brands fa-python", "category": "backend", "level": "+3 años",
     "blurb": "Scripts, automatización y web"},
    {"name": "Django", "icon": "fa-solid fa-code", "category": "backend", "level": "+2 años",
     "blurb": "Backends completos como este sitio"},
    {"name": "SQL", "icon": "fa-solid fa-database", "category": "backend", "level": "+4 años",
     "blurb": "Modelado y consultas eficientes"},
    {"name": "Git", "icon": "fa-brands fa-git-alt", "category": "tools", "level": "+4 años",
     "blurb": "Control de versiones y trabajo en equipo"},
    {"name": "Docker", "icon": "fa-brands fa-docker", "category": "tools", "level": "+1 año",
     "blurb": "Entornos reproducibles y deploy"},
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
