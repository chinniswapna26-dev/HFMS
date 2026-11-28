from django.contrib import admin
from .models import MaintenanceStaff, MaintenanceRequest

admin.site.register(MaintenanceStaff)
admin.site.register(MaintenanceRequest)