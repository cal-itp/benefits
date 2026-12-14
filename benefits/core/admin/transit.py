from django.contrib import admin
from django.contrib.auth.models import Group

from benefits.core import models
from benefits.core.admin.enrollment import EnrollmentFlowChoiceField

from .forms import TransitAgencyGroupForm
from .mixins import StaffPermissionMixin


@admin.register(models.TransitAgency)
class TransitAgencyAdmin(StaffPermissionMixin, admin.ModelAdmin):
    def get_exclude(self, request, obj=None):
        fields = []

        if not request.user.is_superuser:
            fields.extend(
                [
                    "sso_domain",
                ]
            )

        if not obj:
            # hide these fields when creating a new agency
            fields.extend(["customer_service_group"])

        return fields or super().get_exclude(request, obj)

    def save_model(self, request, obj, form, change):

        if not change:
            cs_group_name = obj.customer_service_group_name
            customer_service_group = Group.objects.create(name=cs_group_name)
            obj.customer_service_group = customer_service_group
        elif "short_name" in form.changed_data:
            obj.customer_service_group.name = obj.customer_service_group_name
            obj.customer_service_group.save()

        super().save_model(request, obj, form, change)

    def formfield_for_manytomany(self, db_field, request, **kwargs):
        if db_field.name == "enrollment_flows":
            kwargs["form_class"] = EnrollmentFlowChoiceField
        return super().formfield_for_manytomany(db_field, request, **kwargs)


@admin.register(models.TransitAgencyGroup)
class TransitAgencyGroupAdmin(StaffPermissionMixin, admin.ModelAdmin):
    form = TransitAgencyGroupForm
