import datetime
import tempfile
import shutil
from django.test import TestCase, Client, override_settings
from django.urls import reverse
from django.core.files.uploadedfile import SimpleUploadedFile
from blog.models import Post

# Create a temporary directory for tests
TEMP_MEDIA_ROOT = tempfile.mkdtemp()

TEST_STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {
        "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage",
    },
}

@override_settings(STORAGES=TEST_STORAGES, MEDIA_ROOT=TEMP_MEDIA_ROOT)
class BlogHappyPathTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(TEMP_MEDIA_ROOT, ignore_errors=True)

    """
    Tier 1: Feature Coverage (Happy Path)
    Verifies index loading, ordering, detail fetching, navigation links, and truncation.
    Contains at least 5 test cases per feature.
    """
    def setUp(self):
        self.client = Client()
        # Mock image data
        self.mock_image = SimpleUploadedFile(
            name='test_post_image.jpg',
            content=b'\x47\x49\x46\x38\x39\x61\x01\x00\x01\x00\x80\x00\x00\x00\x00\x00\xff\xff\xff\x21\xf9\x04\x01\x00\x00\x00\x00\x2c\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02\x44\x01\x00\x3b',
            content_type='image/jpeg'
        )
        self.post_older = Post.objects.create(
            title="Old Trabajo",
            description="<p>Detailed info on our first work process.</p>",
            date=datetime.date.today() - datetime.timedelta(days=10),
            image=self.mock_image
        )
        self.post_newer = Post.objects.create(
            title="New Trabajo",
            description="<p>Detailed info on our recent work process.</p>",
            date=datetime.date.today(),
            image=self.mock_image
        )

    def test_blog_index_status_and_title(self):
        """TC-HP-D1: Blog index page loads with 200 and matches expected title block"""
        response = self.client.get(reverse('blog:posts'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "<title>Trabajos | José Calleja</title>")
        self.assertContains(response, '<h1 class="section-title fw-bold mb-2">Trabajos</h1>')

    def test_blog_index_posts_ordering_chronological(self):
        """TC-HP-D2: Blog list displays posts in reverse-chronological order"""
        response = self.client.get(reverse('blog:posts'))
        content = response.content.decode('utf-8')
        newer_index = content.find("New Trabajo")
        older_index = content.find("Old Trabajo")
        self.assertTrue(newer_index < older_index, "Newer post should appear before older post.")

    def test_blog_detail_status_and_rendered_fields(self):
        """TC-HP-D3: Post detail view loads successfully and renders title, image, and description"""
        url = reverse('blog:post_detail', args=[self.post_newer.pk])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "New Trabajo")
        self.assertContains(response, self.post_newer.image.url)
        self.assertContains(response, "Detailed info on our recent work process.")

    def test_blog_detail_breadcrumb_back_button(self):
        """TC-HP-D4: Detail page contains breadcrumb / back button referencing catalog index"""
        url = reverse('blog:post_detail', args=[self.post_newer.pk])
        response = self.client.get(url)
        self.assertContains(response, 'href="/trabajos/"')
        self.assertContains(response, "Volver a trabajos")

    def test_blog_index_description_truncation(self):
        """TC-HP-D5: Post descriptions in catalog index are stripped of HTML tags and truncated to 140 chars"""
        long_description_post = Post.objects.create(
            title="Long Description Post",
            description="<p>This is a paragraph with <strong>bold</strong> text. " + ("A" * 150) + "</p>",
            date=datetime.date.today(),
            image=self.mock_image
        )
        response = self.client.get(reverse('blog:posts'))
        self.assertEqual(response.status_code, 200)
        # Verify HTML tags are stripped out
        self.assertNotContains(response, "<p>This is a paragraph")
        self.assertNotContains(response, "<strong>bold</strong>")

        # Verify text representation is truncated to at most 140 characters + ellipsis
        clean_text = "This is a paragraph with bold text. " + ("A" * 150)
        expected_truncate = clean_text[:139] + "…"
        self.assertContains(response, expected_truncate)


@override_settings(STORAGES=TEST_STORAGES, MEDIA_ROOT=TEMP_MEDIA_ROOT)
class BlogBoundaryTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(TEMP_MEDIA_ROOT, ignore_errors=True)

    """
    Tier 2: Boundary / Corner Cases
    Verifies error handling, empty catalog states, format boundaries, and localized pluralizations.
    Contains at least 5 test cases per feature.
    """
    def setUp(self):
        self.client = Client()
        self.mock_image = SimpleUploadedFile(
            name='test_boundary.jpg',
            content=b'\x47\x49\x46\x38\x39\x61\x01\x00\x01\x00\x80\x00\x00\x00\x00\x00\xff\xff\xff\x21\xf9\x04\x01\x00\x00\x00\x00\x2c\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02\x44\x01\x00\x3b',
            content_type='image/jpeg'
        )

    def test_blog_detail_non_existent_id_404(self):
        """TC-BC-D1: Detail view of non-existent post primary key returns 404"""
        url = reverse('blog:post_detail', args=[99999])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 404)

    def test_blog_index_empty_posts(self):
        """TC-BC-D2: Catalog index displays cleanly with 0 posts in database"""
        Post.objects.all().delete()
        response = self.client.get(reverse('blog:posts'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "0 trabajos publicados.")

    def test_blog_invalid_id_format_fails(self):
        """TC-BC-D3: Requesting non-integer post primary keys returns 404"""
        response = self.client.get('/trabajos/abc/')
        self.assertEqual(response.status_code, 404)

    def test_blog_index_single_post_pluralization(self):
        """TC-BC-D4: Index displays singular 'trabajo' count text when exactly 1 post is present"""
        Post.objects.all().delete()
        Post.objects.create(
            title="Single Post",
            description="Detail",
            date=datetime.date.today(),
            image=self.mock_image
        )
        response = self.client.get(reverse('blog:posts'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "1 trabajo publicado.")
        self.assertNotContains(response, "1 trabajos publicados.")

    def test_blog_index_multiple_posts_pluralization(self):
        """TC-BC-D5: Index displays plural 'trabajos' count text when multiple posts are present"""
        Post.objects.all().delete()
        Post.objects.create(
            title="Post 1",
            description="Detail 1",
            date=datetime.date.today(),
            image=self.mock_image
        )
        Post.objects.create(
            title="Post 2",
            description="Detail 2",
            date=datetime.date.today(),
            image=self.mock_image
        )
        response = self.client.get(reverse('blog:posts'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "2 trabajos publicados.")


@override_settings(STORAGES=TEST_STORAGES, MEDIA_ROOT=TEMP_MEDIA_ROOT)
class BlogCrossFeatureTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(TEMP_MEDIA_ROOT, ignore_errors=True)

    """
    Tier 3: Cross-Feature Combinations
    Verifies permanent SEO 301 redirection rules for legacy urls and navigation link integrity.
    """
    def setUp(self):
        self.client = Client()
        self.mock_image = SimpleUploadedFile(
            name='test_cross.jpg',
            content=b'\x47\x49\x46\x38\x39\x61\x01\x00\x01\x00\x80\x00\x00\x00\x00\x00\xff\xff\xff\x21\xf9\x04\x01\x00\x00\x00\x00\x2c\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02\x44\x01\x00\x3b',
            content_type='image/jpeg'
        )
        self.post = Post.objects.create(
            title="Legacy Post",
            description="Legacy post description",
            date=datetime.date.today(),
            image=self.mock_image
        )

    def test_legacy_blog_index_redirect_301(self):
        """TC-CF-D1: GET requests to legacy /blog/ index redirect permanently (301) to canonical /trabajos/"""
        response = self.client.get('/blog/', follow=False)
        self.assertEqual(response.status_code, 301)
        self.assertEqual(response['Location'], '/trabajos/')

    def test_legacy_blog_detail_slash_redirect_301(self):
        """TC-CF-D2: GET requests to legacy detail URL with trailing slash redirect permanently to canonical detail URL"""
        response = self.client.get(f'/blog/{self.post.pk}/', follow=False)
        self.assertEqual(response.status_code, 301)
        self.assertEqual(response['Location'], f'/trabajos/{self.post.pk}/')

    def test_legacy_blog_detail_no_slash_redirect_301(self):
        """TC-CF-D3: GET requests to legacy detail URL without trailing slash redirect permanently to canonical detail URL"""
        response = self.client.get(f'/blog/{self.post.pk}', follow=False)
        self.assertEqual(response.status_code, 301)
        self.assertEqual(response['Location'], f'/trabajos/{self.post.pk}/')

    def test_cross_page_nav_link_integrity_on_detail(self):
        """TC-CF-D4: Navigation bar links on blog pages resolve correctly back to home anchors"""
        url = reverse('blog:post_detail', args=[self.post.pk])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'href="/#experiencia"')
        self.assertContains(response, 'href="/#skills"')
        self.assertContains(response, 'href="/#proyectos"')
        self.assertContains(response, 'href="/#contacto"')


@override_settings(STORAGES=TEST_STORAGES, MEDIA_ROOT=TEMP_MEDIA_ROOT)
class BlogRealWorldTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(TEMP_MEDIA_ROOT, ignore_errors=True)

    """
    Tier 4: Real-World Application Scenarios
    Tests safe unescaped HTML content display and XSS filter robustness.
    """
    def setUp(self):
        self.client = Client()
        self.mock_image = SimpleUploadedFile(
            name='test_realworld.jpg',
            content=b'\x47\x49\x46\x38\x39\x61\x01\x00\x01\x00\x80\x00\x00\x00\x00\x00\xff\xff\xff\x21\xf9\x04\x01\x00\x00\x00\x00\x2c\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02\x44\x01\x00\x3b',
            content_type='image/jpeg'
        )

    def test_blog_detail_safe_html_unescaped(self):
        """TC-RW-D1: Post detail outputs description as unescaped safe HTML allowing rich content"""
        post = Post.objects.create(
            title="Rich HTML Post",
            description="<p>This is a <strong>formatted</strong> paragraph with a list:</p><ul><li>Item 1</li><li>Item 2</li></ul>",
            date=datetime.date.today(),
            image=self.mock_image
        )
        url = reverse('blog:post_detail', args=[post.pk])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "<p>This is a <strong>formatted</strong> paragraph with a list:</p><ul><li>Item 1</li><li>Item 2</li></ul>")

    def test_blog_xss_in_index_escaped(self):
        """TC-RW-D2: HTML scripts and iframe tags are stripped out in index catalog view"""
        post = Post.objects.create(
            title="XSS Post",
            description="<p>Testing text</p><script>alert('XSS')</script><iframe src='javascript:alert(1)'></iframe>",
            date=datetime.date.today(),
            image=self.mock_image
        )
        response = self.client.get(reverse('blog:posts'))
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, "<script>alert('XSS')</script>")
        self.assertNotContains(response, "<iframe")
        self.assertContains(response, "Testing text")
