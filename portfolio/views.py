import logging
from smtplib import SMTPException

from django.conf import settings
from django.contrib import messages
from django.core.mail import BadHeaderError, EmailMessage
from django.db import DatabaseError, connection
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET, require_POST

from .forms import ContactForm
from .models import Project


logger = logging.getLogger(__name__)


# Tecnologías mostradas en la sección Skills del home.
SKILLS = [
    {"name": "JavaScript", "icon": "fa-brands fa-js", "category": "frontend", "level": "+4 años",
     "blurb": "Interactividad y consumo de APIs"},
    {"name": "Angular", "icon": "fa-brands fa-angular", "category": "frontend", "level": "+2 años",
     "blurb": "SPAs con componentes y servicios"},
    {"name": "Next.js", "icon": "fa-solid fa-N", "category": "frontend", "level": "+2 años",
     "blurb": "Framework React para renderizado SSR y SPAs"},
    {"name": "Bootstrap", "icon": "fa-brands fa-bootstrap", "category": "frontend", "level": "+3 años",
     "blurb": "Prototipado rápido de interfaces"},
    {"name": "PHP", "icon": "fa-brands fa-php", "category": "backend", "level": "+3 años",
     "blurb": "Lógica de negocio del lado servidor"},
    {"name": "Symfony", "icon": "fa-brands fa-symfony", "category": "backend", "level": "+2 años",
     "blurb": "Aplicaciones robustas y mantenibles"},
    {"name": "Python", "icon": "fa-brands fa-python", "category": "backend", "level": "+3 años",
     "blurb": "Scripts, automatización y web"},
    {"name": "Django", "icon": "fa-brands fa-django", "category": "backend", "level": "+2 años",
     "blurb": "Backends completos como este sitio"},
    {"name": "SQL", "icon": "fa-solid fa-database", "category": "backend", "level": "+4 años",
     "blurb": "Modelado y consultas eficientes"},
    {"name": "Git", "icon": "fa-brands fa-git-alt", "category": "tools", "level": "+4 años",
     "blurb": "Control de versiones y trabajo en equipo"},
    {"name": "Docker", "icon": "fa-brands fa-docker", "category": "tools", "level": "+1 año",
     "blurb": "Entornos reproducibles y deploy"},
]

# Pilares de Arquitectura y Stack Tecnológico Full-Stack
ARCHITECTURE_PILLARS = [
    {
        "id": "frontend",
        "title": "Frontend & UI/UX Architecture",
        "subtitle": "Interfaces Reactivas & Experiencia de Usuario",
        "icon": "fa-solid fa-laptop-code",
        "description": "Desarrollo de interfaces modernas, adaptables e interactivas enfocadas en la experiencia de usuario, accesibilidad y rendimiento.",
        "techs": [
            {"name": "Angular", "icon": "fa-brands fa-angular", "level": "+2 años"},
            {"name": "JavaScript (ES6+)", "icon": "fa-brands fa-js", "level": "+4 años"},
            {"name": "HTML5 / CSS3", "icon": "fa-brands fa-html5", "level": "+4 años"},
            {"name": "Bootstrap", "icon": "fa-brands fa-bootstrap", "level": "+3 años"},
        ],
        "highlights": [
            "Arquitectura modular basada en componentes y servicios.",
            "Diseño de layouts responsive y animaciones de alto rendimiento.",
            "Consumo y gestión eficiente de APIs RESTful.",
            "Optimización de carga y accesibilidad web."
        ]
    },
    {
        "id": "backend",
        "title": "Backend & System Design",
        "subtitle": "Arquitectura Server-Side & APIs Escalables",
        "icon": "fa-solid fa-server",
        "description": "Construcción de backends robustos, servicios RESTful y lógica de negocio segura con patrones de diseño MVT/MVC.",
        "techs": [
            {"name": "Python / Django", "icon": "fa-brands fa-python", "level": "+3 años"},
            {"name": "PHP / Symfony", "icon": "fa-brands fa-php", "level": "+3 años"},
            {"name": "SQL Databases", "icon": "fa-solid fa-database", "level": "+4 años"},
        ],
        "highlights": [
            "Diseño e integración de APIs RESTful limpias y seguras.",
            "Modelado de datos relacionales y optimización de consultas ORM/SQL.",
            "Autenticación, autorización y seguridad en aplicaciones web.",
            "Estructuración de software siguiendo principios SOLID."
        ]
    },
    {
        "id": "tools",
        "title": "DevOps, Tooling & Workflow",
        "subtitle": "Contenedorización & Entornos de Trabajo",
        "icon": "fa-solid fa-cubes",
        "description": "Entornos de desarrollo reproducibles, control de versiones colaborativo y despliegue continuo en plataformas cloud.",
        "techs": [
            {"name": "Git & GitHub", "icon": "fa-brands fa-git-alt", "level": "+4 años"},
            {"name": "Docker", "icon": "fa-brands fa-docker", "level": "+1 año"},
            {"name": "Linux / Deploys", "icon": "fa-brands fa-linux", "level": "+3 años"},
        ],
        "highlights": [
            "Flujo de trabajo colaborativo estructurado con Git.",
            "Contenedorización de entornos de desarrollo con Docker Compose.",
            "Despliegue y configuración en servidores y plataformas PaaS.",
            "Debugging, optimización y monitoreo de servicios."
        ]
    }
]


@never_cache
def home(request):
    projects = Project.objects.all()
    return render(
        request,
        "home.html",
        {
            "projects": projects,
            "skills": SKILLS,
            "pillars": ARCHITECTURE_PILLARS,
            "contact_form": ContactForm() if settings.CONTACT_FORM_ENABLED else None,
            "contact_form_enabled": settings.CONTACT_FORM_ENABLED,
        },
    )


def project_detail(request, pk):
    project = get_object_or_404(Project, pk=pk)
    return render(request, "project_detail.html", {"project": project})


@never_cache
@require_GET
def healthz(request):
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
    except DatabaseError:
        logger.exception("Health check database query failed")
        return JsonResponse({"status": "error", "database": "unavailable"}, status=503)

    return JsonResponse({"status": "ok"})


@require_POST
def contact(request):
    is_ajax = request.headers.get('x-requested-with') == 'XMLHttpRequest' or 'application/json' in request.headers.get('Accept', '')

    if not settings.CONTACT_FORM_ENABLED:
        message = "El formulario de contacto no está disponible temporalmente. Escríbeme directamente por correo."
        if is_ajax:
            return JsonResponse({"success": False, "message": message}, status=503)
        return HttpResponse(message, status=503, content_type="text/plain; charset=utf-8")

    form = ContactForm(request.POST)
    if form.is_valid():
        name = form.cleaned_data["name"]
        email = form.cleaned_data["email"]
        message = form.cleaned_data["message"]

        try:
            EmailMessage(
                subject=f"[Portafolio] Mensaje de {name}",
                body=f"Nombre: {name}\nEmail: {email}\n\n{message}",
                from_email=settings.DEFAULT_FROM_EMAIL,
                to=[settings.CONTACT_EMAIL],
            ).send(fail_silently=False)
        except (BadHeaderError, OSError, SMTPException):
            logger.exception("Contact email delivery failed")
            error_message = "No se pudo enviar el mensaje. Inténtalo de nuevo más tarde."
            if is_ajax:
                return JsonResponse({"success": False, "message": error_message}, status=503)
            messages.error(request, error_message)
            return redirect(reverse("home") + "#contacto")

        if is_ajax:
            return JsonResponse({"success": True, "message": "¡Gracias por tu mensaje! Te responderé pronto."})
        messages.success(request, "¡Gracias por tu mensaje! Te responderé pronto.")
    else:
        if is_ajax:
            return JsonResponse({"success": False, "errors": form.errors.get_json_data()})
        messages.error(request, "Revisa los campos del formulario e inténtalo de nuevo.")
    return redirect(reverse("home") + "#contacto")
