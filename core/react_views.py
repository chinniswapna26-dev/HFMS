from django.conf import settings
from django.http import FileResponse, Http404
from django.views.decorators.http import require_safe
from django.views.decorators.cache import never_cache


@never_cache
@require_safe
def react_app(request, route=""):

    index = (
        settings.BASE_DIR
        / "frontend"
        / "dist"
        / "index.html"
    )

    if not index.is_file():
        raise Http404("React application is not built.")

    return FileResponse(
        index.open("rb"),
        content_type="text/html"
    )
