from django.contrib import admin
from django.urls import include, path


urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("courses.urls")),
]

handler400 = "courses.error_views.bad_request"
handler403 = "courses.error_views.permission_denied"
handler404 = "courses.error_views.page_not_found"
handler500 = "courses.error_views.server_error"
