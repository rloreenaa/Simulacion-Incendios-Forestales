from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404

from .models import Simulation
from .serializers import (
    SimulationSerializer,
    CreateSimulationSerializer,
    StepSerializer,
    PatchSimulationSerializer,
)
from .engine import create_grid, step, grid_to_list, list_to_grid, tree_density
from .weather import get_suggested_params


class SimulationListCreateView(APIView):
    """
    GET  /api/simulations/  — Lista todas las simulaciones (resumen).
    POST /api/simulations/  — Crea una nueva simulación.

    Body POST:
        size (int, 20-200): tamaño de la cuadrícula NxN
        p    (float, 0-1):  probabilidad de crecimiento de árbol
        f    (float, 0-1):  probabilidad de incendio por rayo

    Respuesta POST:
        Objeto completo de la simulación recién creada (JSON).
    """

    def get(self, request):
        simulations = Simulation.objects.all()
        serializer = SimulationSerializer(simulations, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = CreateSimulationSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        data = serializer.validated_data
        grid = create_grid(data['size'])

        simulation = Simulation.objects.create(
            size=data['size'],
            p=data['p'],
            f=data['f'],
            grid=grid_to_list(grid),
        )

        return Response(
            SimulationSerializer(simulation).data,
            status=status.HTTP_201_CREATED,
        )


class SimulationDetailView(APIView):
    """
    GET    /api/simulations/{id}/  — Devuelve el estado actual completo.
    PATCH  /api/simulations/{id}/  — Modifica p y/o f en caliente.
    DELETE /api/simulations/{id}/  — Elimina la simulación.

    Body PATCH (todos opcionales):
        p (float, 0-1): nueva probabilidad de crecimiento
        f (float, 0-1): nueva probabilidad de rayo

    Respuesta GET y PATCH:
        Objeto completo de la simulación (JSON).
    """

    def get(self, request, pk):
        simulation = get_object_or_404(Simulation, pk=pk)
        return Response(SimulationSerializer(simulation).data)

    def patch(self, request, pk):
        simulation = get_object_or_404(Simulation, pk=pk)
        serializer = PatchSimulationSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        data = serializer.validated_data
        if 'p' in data:
            simulation.p = data['p']
        if 'f' in data:
            simulation.f = data['f']
        simulation.save()

        return Response(SimulationSerializer(simulation).data)

    def delete(self, request, pk):
        simulation = get_object_or_404(Simulation, pk=pk)
        simulation.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class SimulationStepView(APIView):
    """
    POST /api/simulations/{id}/step/  — Avanza la simulación N pasos.

    Se usa POST (y no GET) porque esta operación modifica el estado del servidor,
    viola la idempotencia y la seguridad que HTTP exige a GET.

    Body:
        steps (int, por defecto 1): número de pasos a ejecutar

    Respuesta:
        Objeto completo de la simulación tras ejecutar los pasos (JSON),
        incluyendo grid, p, f, steps_executed, tree_density e histograma.
    """

    def post(self, request, pk):
        simulation = get_object_or_404(Simulation, pk=pk)
        serializer = StepSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        n_steps = serializer.validated_data['steps']
        grid = list_to_grid(simulation.grid)
        histogram = simulation.fire_histogram

        for _ in range(n_steps):
            grid, fire_size = step(grid, simulation.p, simulation.f)
            if fire_size > 0:
                key = str(fire_size)
                histogram[key] = histogram.get(key, 0) + 1

        simulation.grid = grid_to_list(grid)
        simulation.steps_executed += n_steps
        simulation.fire_histogram = histogram
        simulation.save()

        return Response(SimulationSerializer(simulation).data)


class WeatherView(APIView):
    """
    GET /api/weather/?city={ciudad}

    Consulta la API Open-Meteo desde el servidor y devuelve los parámetros
    p y f sugeridos según las condiciones meteorológicas actuales de la ciudad.

    Parámetros de query:
        city (str): nombre de la ciudad

    Respuesta:
        p       (float): probabilidad de crecimiento de árbol sugerida
        f       (float): probabilidad de incendio por rayo sugerida
        weather (dict):  datos meteorológicos usados (temperatura, viento, humedad)
    """

    def get(self, request):
        city = request.query_params.get('city', '').strip()
        if not city:
            return Response(
                {'error': 'El parámetro city es obligatorio.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            result = get_suggested_params(city)
            return Response(result)
        except ValueError as e:
            return Response({'error': str(e)}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response(
                {'error': f'Error al consultar Open-Meteo: {str(e)}'},
                status=status.HTTP_502_BAD_GATEWAY,
            )