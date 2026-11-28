from django.contrib import admin
from .models import Student, HostelBuilding, Room, RoomAllocation

admin.site.register(Student)
admin.site.register(HostelBuilding)
admin.site.register(Room)
admin.site.register(RoomAllocation)