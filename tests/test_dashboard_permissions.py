from http import HTTPStatus
from unittest.mock import patch

import pytest
from django.contrib import admin
from django.contrib.auth.models import Permission
from django.test import override_settings
from django.urls import path, reverse

from dj_craft_tally.sites import CustomAdminSite

site = CustomAdminSite()
site.register(list(admin.site._registry))
urlpatterns = [path("admin/", site.urls)]


@pytest.mark.django_db
@override_settings(ROOT_URLCONF=__name__)
@pytest.mark.parametrize(
    ("role", "expected"),
    [
        ("anonymous", 302),
        ("inactive_superuser", 302),
        ("staff", 403),
        ("viewer", 403),
        ("superuser", 200),
        ("delegate", 200),
    ],
)
def test_dashboard_access(client, django_user_model, monkeypatch, role, expected):
    if role != "anonymous":
        user = django_user_model.objects.create_user(
            username=role,
            is_staff=True,
            is_active=role != "inactive_superuser",
            is_superuser=role in {"inactive_superuser", "superuser"},
        )
        if role == "viewer":
            user.user_permissions.add(Permission.objects.get(codename="view_workshop"))
        if role == "delegate":
            monkeypatch.setattr(
                site, "has_dashboard_permission", lambda request: request.user == user
            )
        client.force_login(user)

    with patch.object(site, "dashboard_context", wraps=site.dashboard_context) as report:
        response = client.get(reverse("admin:crafttally_dashboard"))
        assert response.status_code == expected
        assert report.call_count == int(expected == HTTPStatus.OK)
