from django.contrib import admin
from .models import Cliente, Presupuesto, Detalle


class DetalleInline(admin.TabularInline):
    model = Detalle
    extra = 0


@admin.register(Presupuesto)
class PresupuestoAdmin(admin.ModelAdmin):
    list_display = ('id', 'cliente', 'fecha', 'neto', 'iva', 'total')
    inlines = [DetalleInline]


@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ('id', 'nombre', 'Direccion', 'correo')


@admin.register(Detalle)
class DetalleAdmin(admin.ModelAdmin):
    list_display = ('id', 'presupuesto', 'descripcion', 'cantidad',
                    'precio_unitario', 'subtotal')
