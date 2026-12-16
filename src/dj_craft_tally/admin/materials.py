from decimal import Decimal
from typing import ClassVar

from django.contrib import admin
from django.contrib.admin.views.main import ChangeList
from django.db import models
from django.forms import ModelForm, Textarea
from django.urls import reverse
from django.utils.html import format_html, format_html_join
from django.utils.translation import gettext_lazy as _

from dj_craft_tally.admin._utils import (
    _WIDE_TEXTAREA_MIN_WIDTH,
    DateTimeLayoutAdmin,
    textarea_overrides,
)
from dj_craft_tally.display import format_money, format_quantity
from dj_craft_tally.models import (
    Blueprint,
    BlueprintMaterialRequirement,
    Currency,
    Material,
    MaterialLot,
    ProjectStockReservation,
)
from dj_craft_tally.services import stock_balances


class BlueprintMaterialRequirementForm(ModelForm):
    class Meta:
        model = BlueprintMaterialRequirement
        fields = "__all__"

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        instance = self.instance
        if (
            instance._state.adding
            or instance.quantity is None
            or not instance.material_id
        ):
            return

        unit = instance.material.unit
        value = Decimal(instance.quantity)
        exponent = value.normalize().as_tuple().exponent
        if not isinstance(exponent, int):
            return
        needed = max(0, -exponent)
        places = max(unit.display_decimal_places, needed)
        self.initial["quantity"] = Decimal(f"{value:.{places}f}")
        self.fields["quantity"].widget.attrs["step"] = (
            "1" if places == 0 else f"0.{'0' * (places - 1)}1"
        )


class BlueprintMaterialRequirementInline(admin.TabularInline):
    model = BlueprintMaterialRequirement
    form = BlueprintMaterialRequirementForm
    extra = 0
    formfield_overrides: ClassVar = {
        models.TextField: {
            "widget": Textarea(
                attrs={
                    "rows": 1,
                    "style": "height: 20px; min-width: 250px; resize: vertical;",
                }
            )
        },
    }


@admin.register(Blueprint)
class BlueprintAdmin(admin.ModelAdmin):
    inlines: ClassVar = (BlueprintMaterialRequirementInline,)
    fieldsets: ClassVar = (
        (
            None,
            {
                "fields": (
                    "workshop",
                    "name",
                    "output_name",
                    "output_quantity",
                    "output_unit",
                    "description",
                )
            },
        ),
        (_("Cost estimate"), {"fields": ("display_cost_per_output_unit",)}),
    )
    readonly_fields: ClassVar = ("display_cost_per_output_unit",)
    list_display: ClassVar = (
        "name",
        "workshop",
        "output_name",
        "display_output_quantity",
        "display_cost_per_output_unit",
        "display_available_runs",
        "display_available_output",
    )
    list_select_related: ClassVar = ("output_unit",)
    list_filter: ClassVar = ("workshop",)
    search_fields: ClassVar = ("name", "output_name")
    formfield_overrides: ClassVar = textarea_overrides(
        rows=2, min_width=_WIDE_TEXTAREA_MIN_WIDTH
    )

    @admin.display(description=_("Output quantity"), ordering="output_quantity")
    def display_output_quantity(self, obj):
        return format_quantity(
            obj.output_quantity, obj.output_unit, include_unit_code=True
        )

    @admin.display(description=_("Available runs"))
    def display_available_runs(self, obj):
        if not hasattr(obj, "_page_runs"):
            obj._page_runs = obj.available_runs()
        return obj._page_runs

    @admin.display(description=_("Available output"))
    def display_available_output(self, obj):
        runs = self.display_available_runs(obj)
        return format_quantity(
            None if runs is None else runs * obj.output_quantity,
            obj.output_unit,
            include_unit_code=True,
        )

    @admin.display(description=_("Cost per output unit"))
    def display_cost_per_output_unit(self, obj: Blueprint):
        costs = obj.cost_per_output_unit().cost_per_unit
        if not costs:
            return "-"
        currencies = Currency.objects.in_bulk(costs)
        amounts = format_html_join(
            "<br>",
            "{}",
            (
                (format_money(amount, currencies.get(code)),)
                for code, amount in sorted(costs.items())
            ),
        )
        return format_html('<span class="ct-mono">{}</span>', amounts)


class MaterialLotInline(admin.TabularInline):
    model = MaterialLot
    extra = 0
    can_delete = False
    show_change_link = True
    fields: ClassVar = (
        "reference",
        "received_at",
        "supplier",
        "package_count",
        "display_quantity_per_package",
        "display_cost",
    )
    readonly_fields: ClassVar = fields

    def has_add_permission(self, request, obj=None):
        return False

    def get_queryset(self, request):
        return super().get_queryset(request).select_related("transaction__currency")

    @admin.display(description=_("Quantity per package"))
    def display_quantity_per_package(self, obj):
        return format_quantity(
            obj.quantity_per_package, obj.material.unit, include_unit_code=True
        )

    @admin.display(description=_("Paid"))
    def display_cost(self, obj):
        transaction = getattr(obj, "transaction", None)
        amount = -transaction.amount if transaction else None
        currency = transaction.currency if transaction else None
        return format_money(amount, currency)


class MaterialStockReservationInline(admin.TabularInline):
    model = ProjectStockReservation
    fk_name = "material"
    extra = 0
    can_delete = False
    fields: ClassVar = ("schedule_entry", "display_quantity", "notes")
    readonly_fields: ClassVar = fields

    def has_add_permission(self, request, obj=None):
        return False

    @admin.display(description=_("Quantity"))
    def display_quantity(self, obj):
        return format_quantity(obj.quantity, obj.material.unit, include_unit_code=True)


class MaterialChangeList(ChangeList):
    def get_results(self, request):
        super().get_results(request)
        balances = stock_balances(self.result_list)
        for material in self.result_list:
            material._page_balance = balances[material.pk]


def _stock_balance(material):
    if hasattr(material, "_page_balance"):
        return material._page_balance
    return material.stock_balance()


@admin.register(Material)
class MaterialAdmin(admin.ModelAdmin):
    inlines: ClassVar = (MaterialLotInline, MaterialStockReservationInline)
    list_display: ClassVar = (
        "name",
        "brand",
        "kind",
        "workshop",
        "display_stock_balance",
        "display_scheduled_reservations",
        "display_available_stock",
    )
    list_select_related: ClassVar = ("unit", "workshop")
    list_filter: ClassVar = ("workshop", "kind")
    search_fields: ClassVar = ("name", "brand")
    ordering: ClassVar = ("kind", "name")
    formfield_overrides: ClassVar = textarea_overrides(
        rows=5, min_width=_WIDE_TEXTAREA_MIN_WIDTH
    )

    def get_changelist(self, request, **kwargs):
        return MaterialChangeList

    @admin.display(description=_("Stock balance"))
    def display_stock_balance(self, obj):
        return format_quantity(_stock_balance(obj), obj.unit, include_unit_code=True)

    @admin.display(description=_("Reservations"))
    def display_scheduled_reservations(self, obj):
        return format_quantity(
            obj.scheduled_reservation_balance(), obj.unit, include_unit_code=True
        )

    @admin.display(description=_("Available stock"))
    def display_available_stock(self, obj):
        return format_quantity(
            _stock_balance(obj) - obj.scheduled_reservation_balance(),
            obj.unit,
            include_unit_code=True,
        )

    def get_queryset(self, request):
        return super().get_queryset(request).with_scheduled_reservations()


@admin.register(MaterialLot)
class MaterialLotAdmin(DateTimeLayoutAdmin):
    fieldsets: ClassVar = (
        (
            None,
            {
                "fields": (
                    "material",
                    "reference",
                    "supplier",
                    "package_count",
                    "quantity_per_package",
                    "received_at",
                    "notes",
                )
            },
        ),
    )
    list_display: ClassVar = (
        "received_at",
        "reference",
        "material_link",
        "supplier",
        "package_count",
        "display_quantity_per_package",
        "display_purchase_amount",
    )
    list_select_related: ClassVar = ("material__unit", "transaction__currency")
    list_filter: ClassVar = ("material",)
    ordering: ClassVar = ("-received_at",)
    search_fields: ClassVar = ("reference", "supplier", "material__name")
    formfield_overrides: ClassVar = textarea_overrides(
        rows=2, min_width=_WIDE_TEXTAREA_MIN_WIDTH
    )

    @admin.display(description=_("Material"), ordering="material__name")
    def material_link(self, obj):
        material = obj.material
        url = reverse("admin:crafttally_material_change", args=(material.pk,))
        return format_html(r'<a href="{}">{}</a>', url, material)

    @admin.display(description=_("Quantity per package"), ordering="quantity_per_package")
    def display_quantity_per_package(self, obj):
        return format_quantity(
            obj.quantity_per_package, obj.material.unit, include_unit_code=True
        )

    @admin.display(description=_("Paid"), ordering="transaction__amount")
    def display_purchase_amount(self, obj):
        transaction = getattr(obj, "transaction", None)
        if transaction:
            formatted = format_money(-transaction.amount, transaction.currency)
            return format_html('<span class="ct-mono">{}</span>', formatted)
        return "-"

    def get_readonly_fields(self, request, obj=None):
        if obj:
            return (
                "material",
                "package_count",
                "display_quantity_per_package",
                "received_at",
                "reference",
            )
        return super().get_readonly_fields(request, obj)

    def get_fieldsets(self, request, obj=None):
        fieldsets = super().get_fieldsets(request, obj)
        if obj is None:
            return fieldsets
        return [
            (
                name,
                {
                    **options,
                    "fields": tuple(
                        "display_quantity_per_package"
                        if field == "quantity_per_package"
                        else field
                        for field in options["fields"]
                    ),
                },
            )
            for name, options in fieldsets
        ]
