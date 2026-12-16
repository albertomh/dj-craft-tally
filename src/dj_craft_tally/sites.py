from collections import Counter
from typing import Any, ClassVar

from django.contrib import admin
from django.core.exceptions import PermissionDenied
from django.db.models import F, Max, Q
from django.template.response import TemplateResponse
from django.urls import path

from dj_craft_tally.apps import DjCraftTallyConfig
from dj_craft_tally.display import format_money, format_quantity
from dj_craft_tally.models import (
    Blueprint,
    Currency,
    Equipment,
    InventoryTransaction,
    Material,
    Project,
    Workshop,
)
from dj_craft_tally.services import expenditure_periods, stock_balances


class CustomAdminSite(admin.AdminSite):
    MODEL_ORDER: ClassVar[list[str]] = [
        "Workshop",
        "WorkshopMembership",
        "Equipment",
        "Material",
        "MaterialLot",
        "CurrencyTransaction",
        "Blueprint",
        "Project",
        "ProjectStatusChange",
        "ProjectStockReservation",
        "Activity",
        "Process",
        "ProcessStep",
        "InventoryTransaction",
        "InventoryTransactionLine",
    ]
    # This only hides models from the index and sidebar. Their admin URLs still work.
    # To block access entirely, don't register them (or override has_module_permission
    # on their ModelAdmin).
    HIDDEN_MODELS = frozenset({"crafttally.ProjectSchedule"})
    dashboard_template: ClassVar[str] = "admin/crafttally_index.html"
    STATUS_COLORS: ClassVar[dict[str, str]] = {
        "planned": "ct-status--planned",
        "active": "ct-status--active",
        "completed": "ct-status--completed",
        "stalled": "ct-status--stalled",
        "abandoned": "ct-status--abandoned",
        "on_hold": "ct-status--on-hold",
    }

    def get_app_list(self, request, app_label=None):
        app_list = super().get_app_list(request, app_label)

        order = {name: i for i, name in enumerate(self.MODEL_ORDER)}
        fallback = len(order)

        for app in app_list:
            label = app["app_label"]
            app["models"] = [
                m
                for m in app["models"]
                if f"{label}.{m['object_name']}" not in self.HIDDEN_MODELS
            ]
            if label == DjCraftTallyConfig.label:
                app["models"].sort(key=lambda m: order.get(m["object_name"], fallback))

        return [app for app in app_list if app["models"]]

    def dashboard_context(self, request) -> dict:
        """Return read-only summary metrics for the admin dashboard.

        Host projects can override or extend this method to add their own
        metrics; the default dashboard renders only the keys returned here.
        """
        status_counts = Counter(Project.objects.values_list("status", flat=True))
        projects_by_status = [
            {
                "value": status,
                "label": label,
                "count": status_counts.get(status, 0),
                "color": self.STATUS_COLORS.get(status),
            }
            for status, label in Project.Status.choices
        ]
        currencies = {currency.code: currency for currency in Currency.objects.all()}
        recent = (
            Blueprint.objects.select_related("output_unit")
            .annotate(
                latest_production=Max(
                    "projects__inventory_transactions__occurred_at",
                    filter=Q(
                        projects__inventory_transactions__posted=True,
                        projects__inventory_transactions__kind=InventoryTransaction.Kind.PRODUCE,
                    ),
                )
            )
            .order_by(F("latest_production").desc(nulls_last=True), "name", "pk")[:5]
        )
        blueprints = []
        for blueprint in recent:
            runs = blueprint.available_runs()
            blueprints.append(
                {
                    "pk": blueprint.pk,
                    "name": blueprint.name,
                    "runs": runs,
                    "output": format_quantity(
                        None if runs is None else runs * blueprint.output_quantity,
                        blueprint.output_unit,
                        include_unit_code=True,
                    ),
                    "cost": [
                        {
                            "code": code,
                            "amount": format_money(amount, currencies.get(code)),
                        }
                        for code, amount in sorted(
                            blueprint.cost_per_output_unit().cost_per_unit.items()
                        )
                    ],
                    "last_made": blueprint.latest_production,
                }
            )

        expenditure_periods_data = expenditure_periods()
        expenditure_periods_display = [
            {
                "label": period["label"],
                "entries": [
                    {
                        "code": code,
                        "amount": format_money(amount, currencies.get(code)),
                    }
                    for code, amount in sorted(period["totals"].items())
                ],
            }
            for period in expenditure_periods_data
        ]
        has_expenditure = any(period["entries"] for period in expenditure_periods_display)

        return {
            "workshop_count": Workshop.objects.count(),
            "material_count": Material.objects.count(),
            "equipment_count": Equipment.objects.count(),
            "blueprint_count": Blueprint.objects.count(),
            "project_count": Project.objects.count(),
            "projects_by_status": projects_by_status,
            "blueprints": blueprints,
            "has_expenditure": has_expenditure,
            "expenditure_periods": expenditure_periods_display,
            "recent_transactions": list(
                InventoryTransaction.objects.select_related(
                    "workshop", "project"
                ).order_by("-occurred_at", "-recorded_at")[:5]
            ),
            "materials_running_low": list(
                Material.objects.filter(kind=Material.Kind.INPUT)
                .select_related("workshop", "unit")
                .with_scheduled_reservations()
                .order_by("name", "pk")[:5]
            ),
        }

    def has_dashboard_permission(self, request) -> bool:
        """Can this user see reporting data across all workshops?"""
        return request.user.is_superuser

    def dashboard(self, request, extra_context=None):
        if not self.has_dashboard_permission(request):
            raise PermissionDenied

        context: dict[str, Any] = {
            **self.each_context(request),
            "title": DjCraftTallyConfig.verbose_name,
            "subtitle": None,
            "app_list": self.get_app_list(request),
            **self.dashboard_context(request),
            **(extra_context or {}),
        }
        materials = context.get("materials_running_low", [])
        balances = stock_balances(materials)
        for material in materials:
            reserved = material.scheduled_reservation_balance()
            material.dashboard_stock_balance = format_quantity(
                balances[material.pk], material.unit, include_unit_code=True
            )
            material.display_scheduled_reservation_balance = format_quantity(
                reserved,
                material.unit,
                include_unit_code=True,
            )
            material.display_available_stock_balance = format_quantity(
                balances[material.pk] - reserved,
                material.unit,
                include_unit_code=True,
            )
        request.current_app = self.name
        return TemplateResponse(request, self.dashboard_template, context)

    def get_urls(self):
        dashboard_url = path(
            "crafttally/",
            self.admin_view(self.dashboard),
            name="crafttally_dashboard",
        )
        return [dashboard_url, *super().get_urls()]
