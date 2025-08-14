from django.urls import path
from .views import SomeView

urlpatterns = [
    path('admin/', SomeView, name='admin'),
    path('some-url/', SomeView, name='some-url'),
]