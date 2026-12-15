from django.urls import path

from portfolio.views import healthz

from . import views


urlpatterns = [
    path("", views.home, name="services_home"),
    path("contacto/", views.contact, name="services_contact"),
    path("healthz/", healthz, name="services_healthz"),
    path("robots.txt", views.robots, name="services_robots"),
    path("sitemap.xml", views.sitemap, name="services_sitemap"),
]
