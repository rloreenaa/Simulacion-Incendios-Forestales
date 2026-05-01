import uuid
from django.db import models


class Simulation(models.Model):
    """
    Modelo que representa una simulación de incendios forestales.
    El estado de la cuadrícula se serializa como JSON en la base de datos.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    size = models.IntegerField()
    p = models.FloatField()
    f = models.FloatField()
    grid = models.JSONField()               # Lista de listas con el estado actual
    steps_executed = models.IntegerField(default=0)
    fire_histogram = models.JSONField(default=dict)  # {tamaño: cantidad}
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Simulation {self.id} ({self.size}x{self.size})"