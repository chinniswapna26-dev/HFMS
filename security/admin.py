from django.contrib import admin
from .models import VisitorLog, SecurityIncident

admin.site.register(VisitorLog)
admin.site.register(SecurityIncident)