from django.db import models
from django.contrib.auth.models import User


class Cliente(models.Model):
    nombre = models.CharField(max_length=150)
    Direccion = models.CharField(max_length=150)
    correo = models.EmailField()

    def __str__(self):
        return self.nombre


class Presupuesto(models.Model):
    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE)
    usuario = models.ForeignKey(User, on_delete=models.CASCADE)
    empresa = models.CharField(max_length=150)
    telefono = models.CharField(max_length=50)
    fecha = models.DateTimeField(auto_now_add=True)
    neto = models.IntegerField()
    iva = models.IntegerField()
    total = models.IntegerField()

    def __str__(self):
        return f"Presupuesto #{self.id} - {self.cliente.nombre}"


class Detalle(models.Model):
    presupuesto = models.ForeignKey(
        Presupuesto, on_delete=models.CASCADE, related_name='detalles')
    descripcion = models.CharField(max_length=255)
    cantidad = models.IntegerField()
    precio_unitario = models.IntegerField()
    subtotal = models.IntegerField()

    def __str__(self):
        return f"{self.descripcion} ({self.presupuesto.id})"


class ConfiguracionEmpresa(models.Model):
    usuario = models.OneToOneField(User, on_delete=models.CASCADE)
    empresa = models.CharField(max_length=150, blank=True)
    telefono = models.CharField(max_length=50, blank=True)
    logo = models.ImageField(upload_to='logos/', null=True, blank=True)

    def __str__(self):
        return f"Configuración de {self.usuario.username}"
