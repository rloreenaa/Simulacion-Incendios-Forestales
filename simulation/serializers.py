from rest_framework import serializers
from .models import Simulation
from .engine import tree_density, list_to_grid


class SimulationSerializer(serializers.ModelSerializer):
    """Serializer completo para una simulación."""

    tree_density = serializers.SerializerMethodField()

    class Meta:
        model = Simulation
        fields = [
            'id', 'size', 'p', 'f',
            'grid', 'steps_executed',
            'fire_histogram', 'tree_density',
            'created_at', 'updated_at',
        ]
        read_only_fields = [
            'id', 'grid', 'steps_executed',
            'fire_histogram', 'created_at', 'updated_at',
        ]

    def get_tree_density(self, obj):
        grid = list_to_grid(obj.grid)
        return tree_density(grid)


class CreateSimulationSerializer(serializers.Serializer):
    """Serializer para validar los datos de creación de una simulación."""

    size = serializers.IntegerField(min_value=20, max_value=200)
    p = serializers.FloatField(min_value=0.0, max_value=1.0)
    f = serializers.FloatField(min_value=0.0, max_value=1.0)


class StepSerializer(serializers.Serializer):
    """Serializer para validar el número de pasos a avanzar."""

    steps = serializers.IntegerField(min_value=1, max_value=1000, default=1)


class PatchSimulationSerializer(serializers.Serializer):
    """Serializer para modificar p y/o f en caliente."""

    p = serializers.FloatField(min_value=0.0, max_value=1.0, required=False)
    f = serializers.FloatField(min_value=0.0, max_value=1.0, required=False)