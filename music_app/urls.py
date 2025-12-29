from django.urls import path

from . import views

urlpatterns = [
    path('artists', views.ArtistsView.as_view()),
    path('listen', views.ListenToTrackView.as_view()),
]
