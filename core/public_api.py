from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from hostel.models import HostelBuilding, Room


@api_view(["GET"])
@permission_classes([AllowAny])
def public_statistics(request):

    data = {
        "departments": 4,
        "hostel_buildings": HostelBuilding.objects.count(),
        "hostel_rooms": Room.objects.count(),
        "user_roles": 3,
    }

    return Response(data)