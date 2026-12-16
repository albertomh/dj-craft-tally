# Installation

Install in an existing Django project. The supported combinations are:

| Python | Django |
| --- | --- |
| 3.11 | 5.2 |
| 3.12–3.13 | 5.2, 6.0, 6.1 |
| 3.14 | 6.0, 6.1 |
| 3.15 | 6.1 |

Add the package from your chosen package source, or build and install a wheel from a source
checkout:

```sh
uv build
# In the host project:
uv add /path/to/dj_craft_tally.whl
```

Add the app and configure Django admin in the host project. To use the package's dashboard and
model ordering, replace `django.contrib.admin` with its admin config:

```python
INSTALLED_APPS = [
    # Other Django and host apps, including auth, contenttypes, messages and sessions
    "dj_craft_tally.admin_apps.CustomAdminConfig",
    "dj_craft_tally",
]
```

Include `admin.site.urls` in the host project's URL configuration and run:

```sh
python manage.py migrate
python manage.py createsuperuser
```

Sign in to the admin and create a **Workshop**. Workshop memberships associate host users with
owner or member roles; they do not grant Django permissions or enforce access isolation.
Configure those in the host project.

The migrations provide common units and currencies. Unit and currency entries are read-only in
the supplied admin. Units have a dimension, optional base unit and scale; quantities are not
converted automatically. Display decimal places control rounding in admin, not stored precision.

The custom admin dashboard is at `admin/crafttally/` when admin is mounted at `admin/`. It shows
project counts, blueprint estimates, recent inventory transactions, expenditure and a selection
of input materials. It shows the first five inputs by name because quantities in different
units cannot be ranked together. Blueprints are limited to five by most recent posted
production, then name and ID, with never-produced designs last.

For a local documentation preview:

```sh
uv sync --group docs
uv run zensical serve
```

## Admin dashboard permissions

By default, only active staff users who are superusers can open the global dashboard.
Other active staff receive HTTP 403 even if they have permission to view individual models.

To grant global reporting access to selected staff, subclass `CustomAdminSite` and override
`has_dashboard_permission(self, request)`. Set your admin config's `default_site` to the
dotted path of that subclass. Django still checks active staff access first.

The report includes spending and costs across all workshops. Hosts that restrict rows by
membership must implement their own access policy and override `dashboard_context(request)`
with scoped queries before granting access to restricted users.
