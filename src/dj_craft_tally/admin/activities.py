from typing import ClassVar

from django.contrib import admin
from django.contrib.admin.utils import display_for_field
from django.db.models.fields import Field
from django.urls import reverse
from django.utils.html import format_html
from django.utils.translation import gettext_lazy as _

from dj_craft_tally.admin._utils import (
    _WIDE_TEXTAREA_MIN_WIDTH,
    DateTimeLayoutAdmin,
    textarea_overrides,
)
from dj_craft_tally.models import (
    Activity,
    ActivityMaterial,
    ActivityMeasurement,
    Feedback,
    FeedbackMedia,
    Process,
    ProcessStep,
    Project,
    ProjectSchedule,
    ProjectStatusChange,
    ProjectStockReservation,
)


class ProcessStepInline(admin.TabularInline):
    model = ProcessStep
    extra = 0


@admin.register(Process)
class ProcessAdmin(admin.ModelAdmin):
    inlines: ClassVar = (ProcessStepInline,)
    list_display: ClassVar = ("name", "workshop")
    list_filter: ClassVar = ("workshop",)
    search_fields: ClassVar = ("name", "description")


@admin.register(ProcessStep)
class ProcessStepAdmin(admin.ModelAdmin):
    list_display: ClassVar = ("name", "process_link", "sequence")
    list_filter: ClassVar = ("process__workshop", "process")
    list_select_related: ClassVar = ("process",)
    search_fields: ClassVar = ("name", "process__name")
    formfield_overrides: ClassVar = textarea_overrides(
        rows=5, min_width=_WIDE_TEXTAREA_MIN_WIDTH
    )

    @admin.display(description=_("Process"), ordering="process__name")
    def process_link(self, obj):
        process = obj.process
        url = reverse("admin:crafttally_process_change", args=(process.pk,))
        return format_html(r'<a href="{}">{}</a>', url, process)


class ProjectStatusChangeInline(admin.TabularInline):
    model = ProjectStatusChange
    can_delete = False
    extra = 0
    readonly_fields: ClassVar = (
        "previous_status",
        "status",
        "occurred_at",
        "recorded_at",
        "notes",
    )
    ordering: ClassVar = ("-occurred_at", "-recorded_at")

    def has_add_permission(self, request, obj=None) -> bool:
        return False


class ProjectScheduleInline(admin.TabularInline):
    model = ProjectSchedule
    extra = 0


class FeedbackInline(admin.TabularInline):
    model = Feedback
    extra = 0
    fields: ClassVar = ("notes", "created_at", "media_link")
    exclude: ClassVar = ("recorded_by",)
    readonly_fields: ClassVar = ("created_at", "media_link")
    formfield_overrides: ClassVar = textarea_overrides(
        rows=2, min_width=_WIDE_TEXTAREA_MIN_WIDTH
    )

    def get_queryset(self, request):
        return super().get_queryset(request).select_related("recorded_by")

    @admin.display(description=_("Media"))
    def media_link(self, obj):
        if not obj.pk:
            return "-"
        url = reverse("admin:crafttally_feedback_change", args=(obj.pk,))
        return format_html(r'<a href="{}">{}</a>', url, _("Manage media"))


class FeedbackRecordedByAdminMixin:
    def save_formset(self, request, form, formset, change):
        if formset.model is not Feedback:
            return super().save_formset(request, form, formset, change)

        instances = formset.save(commit=False)
        for obj in formset.deleted_objects:
            obj.delete()
        for instance in instances:
            if instance._state.adding:
                instance.recorded_by = request.user
            instance.save()
        formset.save_m2m()


@admin.register(Project)
class ProjectAdmin(FeedbackRecordedByAdminMixin, DateTimeLayoutAdmin):
    inlines: ClassVar = (
        ProjectScheduleInline,
        ProjectStatusChangeInline,
        FeedbackInline,
    )
    list_display: ClassVar = (
        "name",
        "workshop",
        "blueprint_link",
        "status",
        "completed_at",
    )
    list_select_related: ClassVar = ("blueprint",)
    list_filter: ClassVar = ("workshop", "status")
    search_fields: ClassVar = ("name", "description")
    formfield_overrides: ClassVar = textarea_overrides(
        rows=2, min_width=_WIDE_TEXTAREA_MIN_WIDTH
    )

    @admin.display(description=_("Blueprint"), ordering="blueprint__name")
    def blueprint_link(self, obj):
        blueprint = obj.blueprint
        if blueprint:
            url = reverse("admin:crafttally_blueprint_change", args=(blueprint.pk,))
            return format_html(r'<a href="{}">{}</a>', url, blueprint)
        return "-"

    class Media:
        css: ClassVar = {
            "all": (
                "dj_craft_tally/css/datetime_layout.css",
                "dj_craft_tally/css/project_status_history.css",
            )
        }


@admin.register(ProjectStatusChange)
class ProjectStatusChangeAdmin(admin.ModelAdmin):
    list_display: ClassVar = (
        "occurred_at",
        "project_link",
        "previous_status",
        "status",
        "notes",
    )
    list_filter: ClassVar = ("status",)
    list_select_related: ClassVar = ("project",)
    ordering: ClassVar = ("-occurred_at",)
    readonly_fields: ClassVar = (
        "project",
        "previous_status",
        "status",
        "occurred_at",
        "recorded_at",
        "notes",
    )

    @admin.display(description=_("Project"))
    def project_link(self, obj):
        project = obj.project
        if project:
            url = reverse("admin:crafttally_project_change", args=(project.pk,))
            return format_html(r'<a href="{}">{}</a>', url, project)
        return "-"

    def has_add_permission(self, request) -> bool:
        return False

    def has_change_permission(self, request, obj=None) -> bool:
        return False

    def has_delete_permission(self, request, obj=None) -> bool:
        return False


class ProjectStockReservationInline(admin.TabularInline):
    model = ProjectStockReservation
    extra = 0
    autocomplete_fields: ClassVar = ("material",)

    def formfield_for_dbfield(self, db_field: Field, request, **kwargs) -> Field | None:
        formfield = super().formfield_for_dbfield(db_field, request, **kwargs)
        if db_field.name == "material" and formfield is not None:
            formfield.widget.can_add_related = False
            formfield.widget.can_delete_related = False
        return formfield


@admin.register(ProjectSchedule)
class ProjectScheduleAdmin(DateTimeLayoutAdmin):
    inlines: ClassVar = (ProjectStockReservationInline,)
    list_display: ClassVar = ("project", "starts_at", "status")
    list_filter: ClassVar = ("status", "project__workshop")
    list_select_related: ClassVar = ("project",)
    search_fields: ClassVar = ("project__name", "notes")
    formfield_overrides: ClassVar = textarea_overrides(
        rows=2, min_width=_WIDE_TEXTAREA_MIN_WIDTH
    )


@admin.register(ProjectStockReservation)
class ProjectStockReservationAdmin(admin.ModelAdmin):
    list_display: ClassVar = ("schedule_entry", "material", "quantity")
    list_filter: ClassVar = ("material",)
    formfield_overrides: ClassVar = textarea_overrides(
        rows=5, min_width=_WIDE_TEXTAREA_MIN_WIDTH
    )


class ActivityMeasurementInline(admin.TabularInline):
    model = ActivityMeasurement
    extra = 0
    formfield_overrides: ClassVar = textarea_overrides(rows=1, min_width=200)


class ActivityMaterialInline(admin.TabularInline):
    model = ActivityMaterial
    extra = 0


@admin.register(Activity)
class ActivityAdmin(FeedbackRecordedByAdminMixin, DateTimeLayoutAdmin):
    fields: ClassVar = (
        "workshop",
        "project",
        "name",
        "process_step",
        "blueprint",
        "equipment",
        "reference",
        "cost",
        "outcome",
        "recorded_by",
        "planned_for",
        "occurred_at",
        "notes",
    )
    inlines: ClassVar = (
        ActivityMaterialInline,
        ActivityMeasurementInline,
        FeedbackInline,
    )
    list_display: ClassVar = (
        "occurred_at_link",
        "planned_for",
        "project_link",
        "name",
        "workshop",
        "equipment",
        "outcome",
        "recorded_by",
    )
    readonly_fields: ClassVar = ("recorded_by",)
    list_select_related: ClassVar = ("workshop", "project", "equipment", "recorded_by")
    list_filter: ClassVar = ("workshop", "outcome", "equipment")
    formfield_overrides: ClassVar = textarea_overrides(
        rows=2, min_width=_WIDE_TEXTAREA_MIN_WIDTH
    )

    def save_model(self, request, obj, form, change):
        if not change:
            obj.recorded_by = request.user
        super().save_model(request, obj, form, change)

    @admin.display(description=_("Occurred at"), ordering="occurred_at")
    def occurred_at_link(self, obj):
        if obj.occurred_at is None:
            return self.get_empty_value_display()
        url = reverse("admin:crafttally_activity_change", args=(obj.pk,))
        value = display_for_field(
            obj.occurred_at,
            self.model._meta.get_field("occurred_at"),
            self.get_empty_value_display(),
        )
        return format_html(r'<a href="{}">{}</a>', url, value)

    @admin.display(description=_("Project"), ordering="project__name")
    def project_link(self, obj):
        project = obj.project
        if project:
            url = reverse("admin:crafttally_project_change", args=(project.pk,))
            return format_html(r'<a href="{}">{}</a>', url, project)
        return "-"


class FeedbackMediaInline(admin.TabularInline):
    model = FeedbackMedia
    extra = 0
    fields: ClassVar = ("file",)


@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    exclude: ClassVar = ("recorded_by",)
    inlines: ClassVar = (FeedbackMediaInline,)
    list_display: ClassVar = ("project", "activity", "recorded_by", "created_at")
    list_filter: ClassVar = ("project__workshop", "activity__workshop")
    search_fields: ClassVar = ("notes", "project__name", "activity__name")
    list_select_related: ClassVar = ("project", "activity", "recorded_by")

    def save_model(self, request, obj, form, change):
        if not change:
            obj.recorded_by = request.user
        super().save_model(request, obj, form, change)
