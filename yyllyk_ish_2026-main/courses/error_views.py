from django.shortcuts import render


def bad_request(request, exception=None):
    return render(request, "courses/error.html", {"status_code": 400}, status=400)


def permission_denied(request, exception=None):
    return render(request, "courses/error.html", {"status_code": 403}, status=403)


def page_not_found(request, exception=None):
    return render(request, "courses/error.html", {"status_code": 404}, status=404)


def server_error(request):
    return render(request, "courses/error.html", {"status_code": 500}, status=500)
