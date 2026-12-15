import logging
from smtplib import SMTPException
from urllib.parse import quote, urlencode, urlparse

from django.conf import settings
from django.contrib import messages
from django.core.mail import BadHeaderError, EmailMessage
from django.http import HttpResponse, JsonResponse
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.html import escape
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET, require_POST

from .data import (
    ABOUT_HIGHLIGHTS,
    CAPABILITIES,
    CASE_STUDIES,
    DIGITALSTORE_DEMO,
    MAINTENANCE_PLANS,
    OFFER_BREAKDOWN,
    PREVIEW_PRESETS,
    PROCESS_STEPS,
    SERVICE_OFFERS,
    SERVICE_OPTIONS,
)
from .forms import ServiceInquiryForm


logger = logging.getLogger(__name__)

DEFAULT_CONTACT_SUBJECT = "Cotización de página web"
DEFAULT_CONTACT_BODY = (
    "Hola, José. Tengo un [tipo de negocio] y quiero una web para mostrar "
    "[mis servicios o productos]. ¿Qué opciones tienes?"
)


def _validated_http_url(raw_url: str | None) -> str | None:
    """Acepta solo URLs públicas http/https completas."""
    url = (raw_url or "").strip()
    if not url:
        return None
    parsed = urlparse(url)
    if parsed.scheme in {"http", "https"} and parsed.netloc:
        return url
    return None


def contact_mailto_url(topic: str | None = None) -> str:
    """Construye un enlace mailto con asunto y mensaje sugerido."""
    subject = f"Cotización: {topic}" if topic else DEFAULT_CONTACT_SUBJECT
    body = DEFAULT_CONTACT_BODY
    if topic:
        body = f"{body}\n\nMe interesa: {topic}."
    query = urlencode({"subject": subject, "body": body}, quote_via=quote)
    return f"mailto:{settings.SERVICE_CONTACT_EMAIL}?{query}"


def _build_case_studies() -> tuple[dict, ...]:
    cases = list(CASE_STUDIES)
    demo_url = _validated_http_url(getattr(settings, "SERVICES_DIGITALSTORE_DEMO_URL", ""))
    if demo_url:
        cases.append({**DIGITALSTORE_DEMO, "demo_url": demo_url})
    return tuple(cases)


def _home_context(form: ServiceInquiryForm | None = None) -> dict:
    offers = tuple(
        {
            **offer,
            "mailto_url": contact_mailto_url(offer["title"]),
        }
        for offer in SERVICE_OFFERS
    )
    digitalstore_demo_url = _validated_http_url(
        getattr(settings, "SERVICES_DIGITALSTORE_DEMO_URL", "")
    )
    return {
        "service_offers": offers,
        "offer_breakdown": OFFER_BREAKDOWN,
        "capabilities": CAPABILITIES,
        "maintenance_plans": MAINTENANCE_PLANS,
        "process_steps": PROCESS_STEPS,
        "about_highlights": ABOUT_HIGHLIGHTS,
        "preview_presets": PREVIEW_PRESETS,
        "case_studies": _build_case_studies(),
        "digitalstore_demo_url": digitalstore_demo_url,
        "contact_form_enabled": settings.SERVICE_CONTACT_FORM_ENABLED,
        "contact_form": form or (ServiceInquiryForm() if settings.SERVICE_CONTACT_FORM_ENABLED else None),
        "contact_email": settings.SERVICE_CONTACT_EMAIL,
        "contact_mailto_url": contact_mailto_url(),
        "default_contact_subject": DEFAULT_CONTACT_SUBJECT,
        "default_contact_body": DEFAULT_CONTACT_BODY,
        "services_site_url": settings.SERVICES_SITE_URL,
        "services_og_image": settings.SERVICES_OG_IMAGE,
        "google_analytics_id": settings.SERVICES_GOOGLE_ANALYTICS_ID,
        "meta_pixel_id": settings.SERVICES_META_PIXEL_ID,
    }


@never_cache
def home(request):
    return render(request, "services/home.html", _home_context())


def _is_ajax(request) -> bool:
    return (
        request.headers.get("x-requested-with") == "XMLHttpRequest"
        or "application/json" in request.headers.get("Accept", "")
    )


def _contact_redirect(request):
    urlconf = getattr(request, "urlconf", None)
    return redirect(f"{reverse('services_home', urlconf=urlconf)}#contacto")


@require_POST
def contact(request):
    ajax = _is_ajax(request)
    if not settings.SERVICE_CONTACT_FORM_ENABLED:
        message = "El formulario está temporalmente pausado. Escríbeme directo por correo."
        if ajax:
            return JsonResponse({"success": False, "message": message}, status=503)
        messages.error(request, message)
        return _contact_redirect(request)

    form = ServiceInquiryForm(request.POST)
    if not form.is_valid():
        if ajax:
            return JsonResponse(
                {"success": False, "errors": form.errors.get_json_data()}, status=400
            )
        messages.error(request, "Revisa los campos del formulario e inténtalo de nuevo.")
        return _contact_redirect(request)

    service_label = dict(SERVICE_OPTIONS)[form.cleaned_data["service"]]
    body = "\n".join(
        (
            f"Nombre: {form.cleaned_data['name']}",
            f"Empresa o negocio: {form.cleaned_data['business'] or 'No indicado'}",
            f"Email: {form.cleaned_data['email']}",
            f"Servicio: {service_label}",
            "",
            "Idea:",
            form.cleaned_data["idea"],
        )
    )

    try:
        EmailMessage(
            subject=f"[Servicios] Consulta de {form.cleaned_data['name']}",
            body=body,
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[settings.SERVICE_CONTACT_EMAIL],
            reply_to=[form.cleaned_data["email"]],
        ).send(fail_silently=False)
    except (BadHeaderError, OSError, SMTPException):
        logger.exception("Service inquiry email delivery failed")
        message = "No se pudo enviar tu consulta. Inténtalo nuevamente o escríbeme directo por correo."
        if ajax:
            return JsonResponse({"success": False, "message": message}, status=503)
        messages.error(request, message)
        return _contact_redirect(request)

    message = "Gracias. Recibí tu consulta y te responderé pronto."
    if ajax:
        return JsonResponse({"success": True, "message": message})
    messages.success(request, message)
    return _contact_redirect(request)


@require_GET
def robots(request):
    return HttpResponse(
        "\n".join(
            (
                "User-agent: *",
                "Allow: /",
                f"Sitemap: {settings.SERVICES_SITE_URL}/sitemap.xml",
                "",
            )
        ),
        content_type="text/plain; charset=utf-8",
    )


@require_GET
def sitemap(request):
    location = escape(f"{settings.SERVICES_SITE_URL}/")
    content = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        "  <url>\n"
        f"    <loc>{location}</loc>\n"
        "  </url>\n"
        "</urlset>\n"
    )
    return HttpResponse(content, content_type="application/xml; charset=utf-8")
