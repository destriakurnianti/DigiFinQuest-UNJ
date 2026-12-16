from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

urlpatterns = [
    path("", views.landing, name="landing"),
    path("beranda/", views.beranda, name="beranda"),
    path("privasi/", views.privasi, name="privasi"),
    path("masuk/", auth_views.LoginView.as_view(template_name="accounts/masuk.html"), name="login"),
    path("keluar/", auth_views.LogoutView.as_view(), name="logout"),
    path("riset/ekspor.csv", views.ekspor_riset, name="ekspor_riset"),
]
