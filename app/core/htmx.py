from django.http import HttpResponse


def is_htmx(request):
    return request.headers.get("HX-Request") == "true"


def htmx_redirect(url):
    response = HttpResponse("")
    response["HX-Redirect"] = url
    return response
