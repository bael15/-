from django.http import HttpResponse

def SomeView(request):
    return HttpResponse("Hello, this is a view!")
