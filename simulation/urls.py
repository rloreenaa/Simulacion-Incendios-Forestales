from django.urls import path
from .views import (
    SimulationListCreateView,
    SimulationDetailView,
    SimulationStepView,
    WeatherView,
)

urlpatterns = [
    path('simulations/', SimulationListCreateView.as_view(), name='simulation-list-create'),
    path('simulations/<uuid:pk>/', SimulationDetailView.as_view(), name='simulation-detail'),
    path('simulations/<uuid:pk>/step/', SimulationStepView.as_view(), name='simulation-step'),
    path('weather/', WeatherView.as_view(), name='weather'),
]