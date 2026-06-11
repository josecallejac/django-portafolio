from django.db import models
from django.urls import reverse
from datetime import date


class Project(models.Model):
    title = models.CharField(max_length=100)
    description = models.CharField(max_length=250)
    long_description = models.TextField(
        blank=True,
        help_text="Descripción extendida para la página de detalle (admite HTML).",
    )
    image = models.ImageField(upload_to="portfolio/images")
    url = models.URLField(blank=True)
    repo_url = models.URLField(blank=True, help_text="Enlace al repositorio (GitHub).")
    technologies = models.CharField(
        max_length=250,
        blank=True,
        help_text="Tecnologías separadas por coma. Ej: Django, Bootstrap, PostgreSQL",
    )
    date = models.DateField(default=date.today)

    class Meta:
        ordering = ["-date"]

    def __str__(self) -> str:
        return self.title

    def get_absolute_url(self) -> str:
        return reverse("project_detail", args=[self.pk])

    @property
    def technology_list(self) -> list[str]:
        return [tech.strip() for tech in (self.technologies or "").split(",") if tech.strip()]
