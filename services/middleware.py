from django.conf import settings


class ServicesSubdomainMiddleware:
    """Selecciona el URLconf comercial solo para el subdominio de servicios."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        host = request.get_host().split(":", 1)[0].lower().rstrip(".")
        if host in settings.SERVICES_HOSTS:
            request.urlconf = "services.urls"
        return self.get_response(request)
