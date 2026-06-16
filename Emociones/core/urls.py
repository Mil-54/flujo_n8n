from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('predict/emotion', views.predict_emotion, name='predict_emotion'),
    path('api/predict/emotion', views.api_predict_emotion, name='api_predict_emotion'),
]
