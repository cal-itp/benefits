from django.contrib import admin

from benefits.core.admin.mixins import StaffPermissionMixin
from benefits.metro_mobility_wallet import models


@admin.register(models.SubmittableConfig)
class SubmittableConfigAdmin(StaffPermissionMixin, admin.ModelAdmin):
    pass
