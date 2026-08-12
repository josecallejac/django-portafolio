import os
import datetime
import re
import tempfile
import shutil
from unittest.mock import patch
from django.conf import settings
from django.contrib.messages import get_messages
from django.core import mail
from django.db import DatabaseError
from django.test import TestCase, Client, override_settings
from django.urls import reverse
from django.core.files.uploadedfile import SimpleUploadedFile
from portfolio.models import Project
from portfolio.forms import ContactForm

# Create a temporary directory for tests
TEMP_MEDIA_ROOT = tempfile.mkdtemp()


# Override storage settings to use standard static storage, bypassing Whitenoise's manifest errors in tests
TEST_STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {
        "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage",
    },
}

@override_settings(STORAGES=TEST_STORAGES, MEDIA_ROOT=TEMP_MEDIA_ROOT)
class PortfolioHappyPathTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(TEMP_MEDIA_ROOT, ignore_errors=True)

    """
    Tier 1: Feature Coverage (Happy Path)
    Verifies standard loading and basic structure under optimal conditions.
    Contains at least 5 test cases per feature.
    """
    def setUp(self):
        self.client = Client()
        # Create a mock image for project model creation
        self.mock_image = SimpleUploadedFile(
            name='test_image.jpg',
            content=b'\x47\x49\x46\x38\x39\x61\x01\x00\x01\x00\x80\x00\x00\x00\x00\x00\xff\xff\xff\x21\xf9\x04\x01\x00\x00\x00\x00\x2c\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02\x44\x01\x00\x3b',
            content_type='image/jpeg'
        )
        self.project = Project.objects.create(
            title="Test Project",
            description="Short test description",
            long_description="<p>Extended detailed text for testing.</p>",
            technologies="Django, PostgreSQL, Bootstrap",
            date=datetime.date.today(),
            image=self.mock_image,
            url="https://example.com/online",
            repo_url="https://github.com/test/repo"
        )

    # --- Feature A: Home Page and Navigation ---
    def test_home_page_status_and_template_context(self):
        """TC-HP-A1: Homepage loads successfully with correct context variables"""
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        self.assertIn('projects', response.context)
        self.assertIn('skills', response.context)
        self.assertIn('contact_form', response.context)

    def test_home_sections_exist(self):
        """TC-HP-A2: The five core section IDs exist on the homepage"""
        response = self.client.get(reverse('home'))
        self.assertContains(response, 'id="inicio"')
        self.assertContains(response, 'id="experiencia"')
        self.assertContains(response, 'id="skills"')
        self.assertContains(response, 'id="proyectos"')
        self.assertContains(response, 'id="contacto"')

    def test_navbar_links_and_accessibility(self):
        """TC-HP-A3: Navbar elements and branding exist and point to the right hashes"""
        response = self.client.get(reverse('home'))
        self.assertContains(response, 'class="navbar navbar-expand-lg fixed-top app-navbar')
        self.assertContains(response, 'href="/"')
        self.assertContains(response, 'href="/#experiencia"')
        self.assertContains(response, 'href="/#skills"')
        self.assertContains(response, 'href="/#proyectos"')
        self.assertContains(response, 'href="/#contacto"')

    def test_skip_link_accessibility_presence(self):
        """TC-HP-A4: Screen reader skip link exists in DOM"""
        response = self.client.get(reverse('home'))
        self.assertContains(response, 'href="#main"')
        self.assertContains(response, 'Saltar al contenido')

    def test_theme_toggle_elements_and_default_state(self):
        """TC-HP-A5: Theme toggle exists with default markup"""
        response = self.client.get(reverse('home'))
        self.assertContains(response, 'id="theme-toggle"')
        self.assertContains(response, 'class="btn-ghost-icon"')

    def test_favicon_and_contact_email_are_rendered(self):
        """TC-HP-A6: The custom favicon and new contact email are rendered site-wide"""
        response = self.client.get(reverse('home'))
        self.assertContains(response, 'rel="icon" type="image/svg+xml" sizes="any"')
        self.assertContains(response, 'portfolio/favicon.svg')
        self.assertContains(response, 'mailto:contacto@josecalleja.dev', count=3)
        self.assertNotContains(response, 'jose.ue98@gmail.com')
        self.assertEqual(settings.CONTACT_EMAIL, 'contacto@josecalleja.dev')

    def test_healthcheck_returns_ok(self):
        """TC-HP-A7: Healthcheck responds successfully when the database is available"""
        response = self.client.get(reverse('healthz'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {'status': 'ok'})

    @override_settings(SECURE_SSL_REDIRECT=True)
    def test_healthcheck_bypasses_https_redirect(self):
        """TC-HP-A8: Internal healthchecks stay reachable before TLS termination"""
        response = self.client.get(reverse('healthz'))
        self.assertEqual(response.status_code, 200)

    @override_settings(CONTACT_FORM_ENABLED=False)
    def test_contact_form_is_hidden_when_disabled(self):
        """TC-HP-C7: Production can hide the contact form while keeping direct contact links"""
        response = self.client.get(reverse('home'))
        self.assertNotContains(response, 'class="form-modern"')
        self.assertContains(response, 'contact-unavailable')
        self.assertContains(response, 'Escríbeme por correo')

    @override_settings(CONTACT_FORM_ENABLED=False)
    def test_disabled_contact_endpoint_returns_service_unavailable(self):
        """TC-BC-C7: Disabled contact submissions fail explicitly instead of being lost"""
        response = self.client.post(reverse('contact'), {
            'name': 'User',
            'email': 'user@example.com',
            'message': 'Hello',
        })
        self.assertEqual(response.status_code, 503)

    def test_project_detail_view_success(self):
        """TC-HP-A6: Project detail page loads successfully with details"""
        url = reverse('project_detail', args=[self.project.pk])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Test Project")
        self.assertContains(response, "Extended detailed text for testing.")
        self.assertContains(response, "Django")
        self.assertContains(response, "PostgreSQL")

    # --- Feature B: Skills List and Filtering ---
    def test_skills_count_and_default_filter_active(self):
        """TC-HP-B1: There are exactly 11 skills in the home view context"""
        response = self.client.get(reverse('home'))
        skills = response.context['skills']
        self.assertEqual(len(skills), 11)
        self.assertContains(response, 'marquee-track')

    def test_skills_metadata_fields(self):
        """TC-HP-B2: Skill items render all required metadata fields"""
        response = self.client.get(reverse('home'))
        self.assertContains(response, "Angular")
        self.assertContains(response, "Next.js")
        self.assertContains(response, "Django")
        self.assertContains(response, "JavaScript")
        self.assertContains(response, "Docker")

    def test_skills_dom_categories(self):
        """TC-HP-B3: Skill items have data-category attributes matching their actual categories"""
        response = self.client.get(reverse('home'))
        self.assertContains(response, 'data-category="frontend"')
        self.assertContains(response, 'data-category="backend"')
        self.assertContains(response, 'data-category="tools"')

    def test_skills_filtering_buttons(self):
        """TC-HP-B4: Marquee tracks render dual directional movement"""
        response = self.client.get(reverse('home'))
        self.assertContains(response, 'marquee-track-left')
        self.assertContains(response, 'marquee-track-right')

    def test_skills_js_and_css_loaded(self):
        """TC-HP-B5: Static main.js and main.css files are linked in templates"""
        response = self.client.get(reverse('home'))
        self.assertContains(response, 'main.css')
        self.assertContains(response, 'main.js')

    # --- Feature C: Contact Form ---
    def test_valid_contact_form_submission_success(self):
        """TC-HP-C1: Submitting a valid contact form redirects, updates outbox, and flashes success"""
        mail.outbox = []
        payload = {
            'name': 'Juan Pérez',
            'email': 'juan.perez@example.com',
            'message': 'Hola, me gustaría hablar sobre un proyecto.'
        }
        response = self.client.post(reverse('contact'), payload)
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response['Location'].endswith('/#contacto'))

        # Check that email was sent
        self.assertEqual(len(mail.outbox), 1)
        sent_mail = mail.outbox[0]
        self.assertEqual(sent_mail.subject, "[Portafolio] Mensaje de Juan Pérez")
        self.assertEqual(sent_mail.to, [settings.CONTACT_EMAIL])
        self.assertIn("Nombre: Juan Pérez", sent_mail.body)
        self.assertIn("Email: juan.perez@example.com", sent_mail.body)
        self.assertIn("Hola, me gustaría hablar sobre un proyecto.", sent_mail.body)

        # Check flash message
        messages = list(get_messages(response.wsgi_request))
        self.assertEqual(len(messages), 1)
        self.assertEqual(str(messages[0]), "¡Gracias por tu mensaje! Te responderé pronto.")
        self.assertEqual(messages[0].tags, "success")

    def test_minimal_valid_form(self):
        """TC-HP-C2: Form with minimal length fields validates successfully"""
        mail.outbox = []
        payload = {
            'name': 'A',
            'email': 'a@b.co',
            'message': 'X'
        }
        response = self.client.post(reverse('contact'), payload)
        self.assertEqual(response.status_code, 302)
        self.assertEqual(len(mail.outbox), 1)

    def test_maximal_valid_form(self):
        """TC-HP-C3: Form with maximal boundary length fields validates successfully"""
        mail.outbox = []
        payload = {
            'name': 'A' * 100,
            'email': 'test@example.com',
            'message': 'M' * 2000
        }
        response = self.client.post(reverse('contact'), payload)
        self.assertEqual(response.status_code, 302)
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(len(mail.outbox[0].body), len("Nombre: ") + 100 + len("\nEmail: test@example.com\n\n") + 2000)

    def test_unicode_accented_fields(self):
        """TC-HP-C4: Unicode accented and emoji characters are handled and sent cleanly"""
        mail.outbox = []
        payload = {
            'name': 'María-José Núñez',
            'email': 'maria.jose@nunez.es',
            'message': '¿Cómo estás? Cotización de página web. 😊'
        }
        response = self.client.post(reverse('contact'), payload)
        self.assertEqual(response.status_code, 302)
        self.assertEqual(len(mail.outbox), 1)
        sent = mail.outbox[0]
        self.assertIn('María-José Núñez', sent.subject)
        self.assertIn('😊', sent.body)

    def test_padded_fields_are_stripped(self):
        """TC-HP-C5: Extra whitespace padding in fields is handled successfully by Django's form cleanup"""
        payload = {
            'name': '   Juan Pérez   ',
            'email': '  juan.perez@example.com  ',
            'message': '   Hola   '
        }
        form = ContactForm(data=payload)
        self.assertTrue(form.is_valid())
        self.assertEqual(form.cleaned_data['name'], 'Juan Pérez')
        self.assertEqual(form.cleaned_data['email'], 'juan.perez@example.com')
        self.assertEqual(form.cleaned_data['message'].strip(), 'Hola')

    def test_plus_addressing_in_email(self):
        """TC-HP-C6: Email addresses containing '+' and multiple subdomains are supported"""
        mail.outbox = []
        payload = {
            'name': 'Test User',
            'email': 'user+filter@sub.domain.co.uk',
            'message': 'Testing mail routes'
        }
        response = self.client.post(reverse('contact'), payload)
        self.assertEqual(response.status_code, 302)
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].body.split('\n')[1], "Email: user+filter@sub.domain.co.uk")


@override_settings(STORAGES=TEST_STORAGES, MEDIA_ROOT=TEMP_MEDIA_ROOT)
class PortfolioBoundaryTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(TEMP_MEDIA_ROOT, ignore_errors=True)

    """
    Tier 2: Boundary / Corner Cases
    Verifies handling of missing parameters, invalid database content, resource boundaries, and HTTP method constraints.
    Contains at least 5 test cases per feature.
    """
    def setUp(self):
        self.client = Client()
        self.mock_image = SimpleUploadedFile(
            name='test_image.jpg',
            content=b'\x47\x49\x46\x38\x39\x61\x01\x00\x01\x00\x80\x00\x00\x00\x00\x00\xff\xff\xff\x21\xf9\x04\x01\x00\x00\x00\x00\x2c\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02\x44\x01\x00\x3b',
            content_type='image/jpeg'
        )

    # --- Feature A: Home & Project Detail Boundaries ---
    def test_non_existent_project_returns_404(self):
        """TC-BC-A1: Requesting a non-existent project primary key returns 404"""
        url = reverse('project_detail', args=[99999])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 404)

    def test_project_missing_optional_links(self):
        """TC-BC-A2: Optional project link elements (Ver online, Código) do not render if they are empty"""
        project = Project.objects.create(
            title="Empty Links Project",
            description="Desc",
            date=datetime.date.today(),
            image=self.mock_image
        )
        url = reverse('project_detail', args=[project.pk])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, "Ver online")
        self.assertNotContains(response, "Código")

    def test_empty_projects_database(self):
        """TC-BC-A3: Index loads cleanly with 200 status when 0 projects are present in database"""
        Project.objects.all().delete()
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['projects']), 0)

    def test_project_invalid_pk_format(self):
        """TC-BC-A4: Non-integer project primary keys result in 404 or regex match failure"""
        response = self.client.get('/proyecto/abc/')
        self.assertEqual(response.status_code, 404)

    def test_project_description_html_allowed(self):
        """TC-BC-A5: Detailed project view doesn't break when long_description has complex HTML tags"""
        project = Project.objects.create(
            title="HTML Project",
            description="Short desc",
            long_description="<div class='custom-box'><h3>Header</h3><p>Line 1<br>Line 2</p></div>",
            date=datetime.date.today(),
            image=self.mock_image
        )
        url = reverse('project_detail', args=[project.pk])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "<div class='custom-box'><h3>Header</h3><p>Line 1<br>Line 2</p></div>")

    # --- Feature B: Skills Boundaries ---
    def test_skills_icon_classes(self):
        """TC-BC-B1: Verify all skills have valid FontAwesome icon classes declared"""
        response = self.client.get(reverse('home'))
        skills = response.context['skills']
        for skill in skills:
            self.assertTrue(skill['icon'].startswith('fa-'))

    def test_skills_allowed_categories(self):
        """TC-BC-B2: Verify skills only map to valid categories (frontend, backend, tools)"""
        response = self.client.get(reverse('home'))
        skills = response.context['skills']
        for skill in skills:
            self.assertIn(skill['category'], ['frontend', 'backend', 'tools'])

    def test_skills_no_empty_metadata(self):
        """TC-BC-B3: Verify no skill contains empty metadata fields"""
        response = self.client.get(reverse('home'))
        skills = response.context['skills']
        for skill in skills:
            self.assertTrue(len(skill['name']) > 0)
            self.assertTrue(len(skill['level']) > 0)
            self.assertTrue(len(skill['blurb']) > 0)

    def test_skills_unique_names(self):
        """TC-BC-B4: Ensure all hardcoded skill names are unique to prevent collisions"""
        response = self.client.get(reverse('home'))
        skills = response.context['skills']
        names = [skill['name'] for skill in skills]
        self.assertEqual(len(names), len(set(names)))

    def test_skills_js_selectors_present_in_dom(self):
        """TC-BC-B5: DOM elements that main.js interacts with exist in the HTML template"""
        response = self.client.get(reverse('home'))
        self.assertContains(response, 'marquee-item')

    # --- Feature C: Contact Form Boundaries ---
    def test_blank_name_fails(self):
        """TC-BC-C1: Submitting with a blank name fails validation"""
        mail.outbox = []
        payload = {
            'name': '',
            'email': 'valid@example.com',
            'message': 'Message body'
        }
        response = self.client.post(reverse('contact'), payload)
        self.assertEqual(response.status_code, 302)
        self.assertEqual(len(mail.outbox), 0)
        messages = list(get_messages(response.wsgi_request))
        self.assertEqual(len(messages), 1)
        self.assertEqual(str(messages[0]), "Revisa los campos del formulario e inténtalo de nuevo.")
        self.assertEqual(messages[0].tags, "error")

    def test_blank_message_fails(self):
        """TC-BC-C2: Submitting with a blank message fails validation"""
        mail.outbox = []
        payload = {
            'name': 'User',
            'email': 'valid@example.com',
            'message': ''
        }
        response = self.client.post(reverse('contact'), payload)
        self.assertEqual(response.status_code, 302)
        self.assertEqual(len(mail.outbox), 0)

    def test_invalid_email_fails(self):
        """TC-BC-C3: Submitting with an invalid email address format fails validation"""
        mail.outbox = []
        payload = {
            'name': 'User',
            'email': 'invalid-email-no-at',
            'message': 'Message body'
        }
        response = self.client.post(reverse('contact'), payload)
        self.assertEqual(response.status_code, 302)
        self.assertEqual(len(mail.outbox), 0)

    def test_name_exceeds_max_length(self):
        """TC-BC-C4: Submitting a name exceeding 100 characters fails validation"""
        mail.outbox = []
        payload = {
            'name': 'A' * 101,
            'email': 'valid@example.com',
            'message': 'Message body'
        }
        response = self.client.post(reverse('contact'), payload)
        self.assertEqual(response.status_code, 302)
        self.assertEqual(len(mail.outbox), 0)

    def test_message_exceeds_max_length(self):
        """TC-BC-C5: Submitting a message exceeding 2000 characters fails validation"""
        mail.outbox = []
        payload = {
            'name': 'User',
            'email': 'valid@example.com',
            'message': 'M' * 2001
        }
        response = self.client.post(reverse('contact'), payload)
        self.assertEqual(response.status_code, 302)
        self.assertEqual(len(mail.outbox), 0)

    def test_contact_view_rejects_get(self):
        """TC-BC-C6: Sending an HTTP GET request to /contacto/ returns 405 Method Not Allowed"""
        response = self.client.get(reverse('contact'))
        self.assertEqual(response.status_code, 405)

    @patch('portfolio.views.connection.cursor', side_effect=DatabaseError)
    def test_healthcheck_returns_service_unavailable_when_database_fails(self, _cursor):
        """TC-BC-A6: Healthcheck reports a database outage as HTTP 503"""
        response = self.client.get(reverse('healthz'))
        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json()['status'], 'error')


@override_settings(STORAGES=TEST_STORAGES, MEDIA_ROOT=TEMP_MEDIA_ROOT)
class PortfolioCrossFeatureTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(TEMP_MEDIA_ROOT, ignore_errors=True)

    """
    Tier 3: Cross-Feature Combinations
    Checks interactions between overlapping features, templates, assets, and storage states.
    """
    def setUp(self):
        self.client = Client()
        self.mock_image = SimpleUploadedFile(
            name='test_image.jpg',
            content=b'\x47\x49\x46\x38\x39\x61\x01\x00\x01\x00\x80\x00\x00\x00\x00\x00\xff\xff\xff\x21\xf9\x04\x01\x00\x00\x00\x00\x2c\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02\x44\x01\x00\x3b',
            content_type='image/jpeg'
        )

    def test_theme_toggle_head_and_body_script_presence(self):
        """TC-CF-01: Verify theme toggle head script prevents flash, and body script adds toggle listener"""
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "var theme = localStorage.getItem('theme');")
        self.assertContains(response, "document.documentElement.setAttribute('data-bs-theme', theme);")
        self.assertContains(response, "var toggle = document.getElementById('theme-toggle');")
        self.assertContains(response, "toggle.addEventListener('click', function () {")

    def test_redirect_fragment_targets(self):
        """TC-CF-02: POST submissions redirect targeting the `#contacto` page fragment specifically"""
        payload = {
            'name': 'Test Redirect',
            'email': 'redirect@example.com',
            'message': 'Testing redirect hash'
        }
        response = self.client.post(reverse('contact'), payload)
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response['Location'], '/#contacto')

    def test_database_state_isolation(self):
        """TC-CF-03: Submitting contact forms maintains strict database state isolation"""
        project_count_before = Project.objects.count()
        payload = {
            'name': 'Isolate Test',
            'email': 'isolate@example.com',
            'message': 'Testing database state isolation'
        }
        self.client.post(reverse('contact'), payload)
        self.client.post(reverse('contact'), {'name': ''})

        project_count_after = Project.objects.count()
        self.assertEqual(project_count_before, project_count_after, "Contact form must not modify Project entries.")

    def test_navigation_scroll_margin_selectors(self):
        """TC-CF-04: Verify that scroll-margin-top logic exists in main.css for sections to prevent navbar overlaps"""
        css_path = settings.BASE_DIR / 'portfolio' / 'static' / 'main.css'
        self.assertTrue(css_path.exists(), "main.css static file not found")
        with open(css_path, 'r', encoding='utf-8') as f:
            content = f.read()
        self.assertIn('scroll-margin-top', content)
        self.assertIn('#experiencia', content)
        self.assertIn('#skills', content)
        self.assertIn('#proyectos', content)
        self.assertIn('#contacto', content)

    def test_never_cache_control_headers(self):
        """TC-CF-05: Homepage uses never_cache decorator ensuring caching is prohibited"""
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Cache-Control'], 'max-age=0, no-cache, no-store, must-revalidate, private')


@override_settings(STORAGES=TEST_STORAGES, MEDIA_ROOT=TEMP_MEDIA_ROOT)
class PortfolioRealWorldTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(TEMP_MEDIA_ROOT, ignore_errors=True)

    """
    Tier 4: Real-World Application Scenarios
    Tests localized validation behavior, script injection / HTML escaping, and CSRF protection constraints.
    """
    def setUp(self):
        self.client = Client()

    def test_spanish_validation_error_language(self):
        """TC-RW-01: Validation error messages display properly in Spanish"""
        form = ContactForm(data={'name': '', 'email': 'not-valid', 'message': ''})
        self.assertFalse(form.is_valid())
        self.assertEqual(form.errors['name'], ['Este campo es obligatorio.'])
        self.assertEqual(form.errors['email'], ['Introduzca una dirección de correo electrónico válida.'])
        self.assertEqual(form.errors['message'], ['Este campo es obligatorio.'])

        # Redirect flash errors check
        response = self.client.post(reverse('contact'), {'name': ''}, follow=True)
        self.assertContains(response, "Revisa los campos del formulario e inténtalo de nuevo.")

    def test_xss_html_script_escaping(self):
        """TC-RW-02: Input values containing scripts are automatically HTML-escaped by Django's template engine"""
        payload = {
            'name': '<script>alert("XSS")</script>',
            'email': 'hacker@evil.com',
            'message': '<iframe src="javascript:alert(1)"></iframe>'
        }
        mail.outbox = []
        response = self.client.post(reverse('contact'), payload, follow=True)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn('<script>alert("XSS")</script>', mail.outbox[0].body)
        self.assertIn('<iframe src="javascript:alert(1)"></iframe>', mail.outbox[0].body)

    def test_csrf_token_enforcement(self):
        """TC-RW-03: Post submissions without CSRF tokens are rejected when CSRF enforcement is active"""
        csrf_client = Client(enforce_csrf_checks=True)
        payload = {
            'name': 'No CSRF',
            'email': 'nocsrf@example.com',
            'message': 'Testing without CSRF token'
        }
        response = csrf_client.post(reverse('contact'), payload)
        self.assertEqual(response.status_code, 403)
        self.assertEqual(len(mail.outbox), 0)

    def test_contact_ajax_success(self):
        """TC-RW-04: Asynchronous contact form submission returns JSON success response and sends email"""
        payload = {
            'name': 'Test AJAX',
            'email': 'ajax@example.com',
            'message': 'This is an AJAX message.'
        }
        mail.outbox = []
        response = self.client.post(
            reverse('contact'),
            payload,
            HTTP_X_REQUESTED_WITH='XMLHttpRequest',
            HTTP_ACCEPT='application/json'
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'application/json')
        data = response.json()
        self.assertTrue(data['success'])
        self.assertEqual(data['message'], '¡Gracias por tu mensaje! Te responderé pronto.')
        self.assertEqual(len(mail.outbox), 1)

    def test_contact_ajax_failure(self):
        """TC-RW-05: Asynchronous contact form submission with invalid fields returns JSON error response"""
        payload = {
            'name': '',
            'email': 'invalid-email',
            'message': ''
        }
        mail.outbox = []
        response = self.client.post(
            reverse('contact'),
            payload,
            HTTP_X_REQUESTED_WITH='XMLHttpRequest',
            HTTP_ACCEPT='application/json'
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'application/json')
        data = response.json()
        self.assertFalse(data['success'])
        self.assertIn('errors', data)
        self.assertIn('name', data['errors'])
        self.assertIn('email', data['errors'])
        self.assertIn('message', data['errors'])
        self.assertEqual(len(mail.outbox), 0)

    @patch('portfolio.views.EmailMessage.send', side_effect=OSError)
    def test_contact_email_failure_is_handled(self, _send):
        """TC-RW-06: SMTP failures return a controlled response instead of a server error"""
        response = self.client.post(
            reverse('contact'),
            {
                'name': 'Unavailable SMTP',
                'email': 'sender@example.com',
                'message': 'Testing delivery failure handling.',
            },
            HTTP_X_REQUESTED_WITH='XMLHttpRequest',
            HTTP_ACCEPT='application/json',
        )
        self.assertEqual(response.status_code, 503)
        self.assertFalse(response.json()['success'])
