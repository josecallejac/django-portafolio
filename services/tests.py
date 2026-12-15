from unittest.mock import patch
from urllib.parse import parse_qs, urlparse

from django.core import mail
from django.test import Client, TestCase, override_settings

from .views import DEFAULT_CONTACT_BODY, DEFAULT_CONTACT_SUBJECT, contact_mailto_url


SERVICES_HOST = "servicios.josecalleja.dev"
TEST_STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
}
BASE_SETTINGS = {
    "ALLOWED_HOSTS": ["testserver", "josecalleja.dev", SERVICES_HOST],
    "SERVICES_HOSTS": [SERVICES_HOST],
    "SERVICES_SITE_URL": f"https://{SERVICES_HOST}",
    "SERVICE_CONTACT_FORM_ENABLED": True,
    "SERVICE_CONTACT_EMAIL": "contacto@josecalleja.dev",
    "EMAIL_BACKEND": "django.core.mail.backends.locmem.EmailBackend",
    "SERVICES_DIGITALSTORE_DEMO_URL": "",
    "STORAGES": TEST_STORAGES,
}


@override_settings(**BASE_SETTINGS)
class ServicesSubdomainTests(TestCase):
    def setUp(self):
        self.client = Client(HTTP_HOST=SERVICES_HOST)

    def test_services_host_renders_the_commercial_landing(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "services/home.html")
        self.assertContains(
            response,
            "Una web para que tus clientes vean tus servicios y te escriban por WhatsApp",
        )
        self.assertContains(response, "Puesta en marcha")
        self.assertContains(response, "Mantención mensual")
        self.assertContains(response, "Qué se cotiza aparte")
        self.assertContains(response, "Desde $200.000 CLP")
        self.assertContains(response, "Mantención Negocio")
        self.assertContains(response, "Cotizar por correo")
        self.assertNotContains(response, "https://wa.me/")
        self.assertNotContains(response, "Cotizar por WhatsApp")

    def test_illustrative_bike_workshop_case_is_shown_without_claiming_real_client(self):
        response = self.client.get("/")
        self.assertContains(response, "Taller de Bicicletas de Barrio")
        self.assertContains(response, "Ejemplo ilustrativo")
        self.assertContains(response, "no corresponde a un cliente real")
        self.assertContains(response, "Escanea el QR")
        self.assertContains(response, "Consulta servicios")
        self.assertContains(response, "Escribe por WhatsApp")

    def test_interactive_simulator_and_quote_builder_controls_render(self):
        response = self.client.get("/")
        self.assertContains(response, 'id="preview-presets-data"')
        self.assertContains(response, "data-sim-name")
        self.assertContains(response, "Barbería")
        self.assertContains(response, "Panadería")
        self.assertContains(response, "Turismo")
        self.assertContains(response, "data-select-offer")
        self.assertContains(response, "data-toggle-extra")
        self.assertContains(response, "data-select-maintenance")
        self.assertContains(response, "data-quote-dock")
        self.assertContains(response, "data-process-explorer")
        self.assertContains(response, "data-case-walkthrough")

    def test_production_tourism_experience_is_framed_discreetly_without_employer_names(self):
        response = self.client.get("/")
        self.assertContains(response, "Ruta del Vino")
        self.assertContains(response, "Ruta de Casablanca")
        self.assertContains(response, "Webpay")
        self.assertContains(response, "plataforma de turismo y reservas")
        self.assertNotContains(response, "Tourpay")
        self.assertNotContains(response, "TS Latam")

    def test_digitalstore_demo_button_is_hidden_when_url_is_missing_or_invalid(self):
        response = self.client.get("/")
        self.assertNotContains(response, "Ver demo")
        self.assertNotContains(response, "DigitalStore")

        with override_settings(SERVICES_DIGITALSTORE_DEMO_URL="javascript:alert(1)"):
            invalid_response = self.client.get("/")
            self.assertNotContains(invalid_response, "Ver demo")
            self.assertNotContains(invalid_response, "DigitalStore")

    @override_settings(SERVICES_DIGITALSTORE_DEMO_URL="https://digitalstore.example.cl")
    def test_digitalstore_demo_link_appears_when_public_url_is_configured(self):
        response = self.client.get("/")
        self.assertContains(response, "DigitalStore")
        self.assertContains(response, "Ver demo")
        self.assertContains(response, 'href="https://digitalstore.example.cl"')

    def test_main_host_keeps_the_portfolio_home(self):
        response = self.client.get("/", HTTP_HOST="josecalleja.dev")
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "home.html")
        self.assertContains(response, "Experiencia Profesional")
        self.assertContains(response, "https://servicios.josecalleja.dev")

    def test_services_page_has_seo_and_social_metadata(self):
        response = self.client.get("/")
        self.assertContains(response, '<link rel="canonical" href="https://servicios.josecalleja.dev/">')
        self.assertContains(response, 'property="og:title"')
        self.assertContains(response, 'name="twitter:description"')
        self.assertContains(response, "portfolio/favicon.svg")
        self.assertContains(response, "services/services.css")
        self.assertNotContains(response, "bootstrap@")
        self.assertNotContains(response, "font-awesome")

    def test_analytics_scripts_stay_configurable_and_intact(self):
        default_response = self.client.get("/")
        self.assertNotContains(default_response, "googletagmanager.com/gtag/js")
        self.assertNotContains(default_response, "connect.facebook.net")

        with override_settings(
            SERVICES_GOOGLE_ANALYTICS_ID="G-TEST123456",
            SERVICES_META_PIXEL_ID="1234567890",
        ):
            tracked_response = self.client.get("/")
            self.assertContains(tracked_response, "https://www.googletagmanager.com/gtag/js?id=G-TEST123456")
            self.assertContains(tracked_response, "fbq('init', '1234567890');")

    def test_robots_and_sitemap_are_served_from_services_host(self):
        robots = self.client.get("/robots.txt")
        sitemap = self.client.get("/sitemap.xml")
        self.assertEqual(robots.status_code, 200)
        self.assertContains(robots, "Sitemap: https://servicios.josecalleja.dev/sitemap.xml")
        self.assertEqual(sitemap.status_code, 200)
        self.assertContains(sitemap, "https://servicios.josecalleja.dev/")

    def test_contact_mailto_url_prefills_subject_and_suggested_message(self):
        url = contact_mailto_url()
        self.assertTrue(url.startswith("mailto:contacto@josecalleja.dev?"))
        query = parse_qs(urlparse(url).query)
        self.assertEqual(query["subject"], [DEFAULT_CONTACT_SUBJECT])
        self.assertEqual(query["body"], [DEFAULT_CONTACT_BODY])

        topic_url = contact_mailto_url("Web para Negocios")
        topic_query = parse_qs(urlparse(topic_url).query)
        self.assertEqual(topic_query["subject"], ["Cotización: Web para Negocios"])
        self.assertIn(DEFAULT_CONTACT_BODY, topic_query["body"][0])
        self.assertIn("Me interesa: Web para Negocios.", topic_query["body"][0])

    @override_settings(SERVICE_CONTACT_FORM_ENABLED=False)
    def test_direct_email_only_contact_works_when_form_is_disabled(self):
        response = self.client.get("/")
        self.assertNotContains(response, "https://wa.me/")
        self.assertNotContains(response, "o usar el formulario")
        self.assertContains(response, "Escríbeme directo por correo")
        self.assertContains(response, "mailto:contacto@josecalleja.dev")
        self.assertContains(response, "Cotizaci%C3%B3n%3A%20Web%20para%20Negocios")

    def test_valid_ajax_inquiry_sends_an_email(self):
        response = self.client.post(
            "/contacto/",
            {
                "name": "María Pérez",
                "business": "Panadería Central",
                "email": "maria@example.com",
                "service": "pagina-web",
                "idea": "Necesito una web para mostrar el negocio y recibir consultas.",
            },
            HTTP_ACCEPT="application/json",
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["success"])
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("Panadería Central", mail.outbox[0].body)
        self.assertEqual(mail.outbox[0].reply_to, ["maria@example.com"])

    def test_invalid_ajax_inquiry_returns_field_errors(self):
        response = self.client.post(
            "/contacto/",
            {"name": "", "email": "not-an-email", "service": "", "idea": ""},
            HTTP_ACCEPT="application/json",
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )
        self.assertEqual(response.status_code, 400)
        self.assertFalse(response.json()["success"])
        self.assertIn("name", response.json()["errors"])
        self.assertIn("email", response.json()["errors"])

    def test_inquiry_form_requires_an_explicit_service_selection(self):
        response = self.client.get("/")
        service_field = response.context["contact_form"].fields["service"]
        self.assertTrue(service_field.required)
        self.assertEqual(service_field.choices[0], ("", "Selecciona una opción"))

    @override_settings(SERVICE_CONTACT_FORM_ENABLED=False)
    def test_disabled_form_returns_service_unavailable_with_email_hint(self):
        response = self.client.post(
            "/contacto/",
            {},
            HTTP_ACCEPT="application/json",
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )
        self.assertEqual(response.status_code, 503)
        self.assertIn("temporalmente", response.json()["message"])
        self.assertIn("correo", response.json()["message"])
        self.assertNotIn("WhatsApp", response.json()["message"])

    @patch("services.views.EmailMessage.send", side_effect=OSError)
    def test_contact_email_error_is_safe(self, _send):
        response = self.client.post(
            "/contacto/",
            {
                "name": "María Pérez",
                "business": "",
                "email": "maria@example.com",
                "service": "otro",
                "idea": "Quiero conversar una idea de proyecto.",
            },
            HTTP_ACCEPT="application/json",
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )
        self.assertEqual(response.status_code, 503)
        self.assertFalse(response.json()["success"])
        self.assertNotIn("WhatsApp", response.json()["message"])
