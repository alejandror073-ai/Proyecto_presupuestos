from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth import logout, login
from django.utils.timezone import now
from django.contrib.auth.forms import UserCreationForm

from .models import Cliente, Presupuesto, Detalle, ConfiguracionEmpresa


# -------------------------
#  PÁGINA PRINCIPAL
# -------------------------
@login_required
def index(request):
    today = now().strftime('%Y-%m-%d')  # FECHA AUTOMÁTICA PARA EL INPUT

    # Traer la configuración de la empresa (logo, datos, etc.)
    config = ConfiguracionEmpresa.objects.filter(usuario=request.user).first()

    return render(request, 'index.html', {
        'today': today,
        'config': config,
    })

# -------------------------
#  GUARDAR PRESUPUESTO
# -------------------------
@login_required
def guardar_presupuesto(request):
    if request.method != 'POST':
        messages.error(request, 'Solicitud inválida.')
        return redirect('index')

    # Datos del cliente
    nombre_cliente = request.POST.get('cliente')
    Direccion = request.POST.get('Direccion')
    correo = request.POST.get('correo')

    # Datos empresa
    empresa = request.POST.get('empresa')
    telefono = request.POST.get('telefono')

    # Filas de servicios
    descripciones = request.POST.getlist('descripcion[]')
    cantidades = request.POST.getlist('cantidad[]')
    precios = request.POST.getlist('precio[]')

    # Crear cliente
    cliente, _ = Cliente.objects.get_or_create(
        nombre=nombre_cliente,
        Direccion=Direccion,
        correo=correo
    )

    # Calcular totales
    neto = 0
    detalles_temporales = []

    for desc, cant, pre in zip(descripciones, cantidades, precios):

        if not desc.strip():
            continue

        try:
            cant_int = int(cant)
            pre_int = int(pre)
        except:
            continue

        subtotal = cant_int * pre_int
        neto += subtotal

        detalles_temporales.append({
            'descripcion': desc,
            'cantidad': cant_int,
            'precio_unitario': pre_int,
            'subtotal': subtotal
        })

    iva = int(neto * 0.19)
    total = neto + iva

    # Crear presupuesto
    presupuesto = Presupuesto.objects.create(
        cliente=cliente,
        usuario=request.user,
        empresa=empresa,
        telefono=telefono,
        neto=neto,
        iva=iva,
        total=total
    )

    # Guardar detalles
    for d in detalles_temporales:
        Detalle.objects.create(
            presupuesto=presupuesto,
            descripcion=d['descripcion'],
            cantidad=d['cantidad'],
            precio_unitario=d['precio_unitario'],
            subtotal=d['subtotal']
        )

    messages.success(request, 'Presupuesto guardado correctamente.')
    return redirect('ver_presupuesto', pk=presupuesto.pk)


# -------------------------
#  LISTADO DE PRESUPUESTOS
# -------------------------
@login_required
def listado_presupuestos(request):
    presupuestos = Presupuesto.objects.filter(
        usuario=request.user).order_by('-fecha', '-id')
    return render(request, 'listado_presupuestos.html', {
        'presupuestos': presupuestos
    })


# -------------------------
#  VER PRESUPUESTO
# -------------------------
@login_required
def ver_presupuesto(request, pk):
    presupuesto = get_object_or_404(
        Presupuesto, pk=pk, usuario=request.user)
    detalles = presupuesto.detalles.all()
    return render(request, 'ver_presupuesto.html', {
        'presupuesto': presupuesto,
        'detalles': detalles
    })


# -------------------------
#  ELIMINAR PRESUPUESTO
# -------------------------
@login_required
def eliminar_presupuesto(request, pk):
    presupuesto = get_object_or_404(
        Presupuesto, pk=pk, usuario=request.user)
    presupuesto.delete()
    messages.success(request, 'Presupuesto eliminado.')
    return redirect('listado_presupuestos')


# -------------------------
#  LISTADO DE CLIENTES
# -------------------------
@login_required
def listado_clientes(request):
    clientes = Cliente.objects.all().order_by('nombre')
    return render(request, 'listado_clientes.html', {
        'clientes': clientes
    })


# -------------------------
#  CREAR CLIENTE
# -------------------------
@login_required
def crear_cliente(request):
    if request.method == 'POST':
        nombre = request.POST.get('nombre')
        Direccion = request.POST.get('Direccion')
        correo = request.POST.get('correo')

        Cliente.objects.create(
            nombre=nombre,
            Direccion=Direccion,
            correo=correo
        )

        messages.success(request, 'Cliente creado correctamente.')
        return redirect('listado_clientes')

    return render(request, 'crear_cliente.html')


# -------------------------
#  PERFIL EMPRESA (LOGO)
# -------------------------
@login_required
def perfil_empresa(request):
    config, created = ConfiguracionEmpresa.objects.get_or_create(usuario=request.user)

    if request.method == "POST":
        nombre = request.POST.get("nombre")
        telefono = request.POST.get("telefono")

        if "logo" in request.FILES:
            config.logo = request.FILES["logo"]

        config.nombre = nombre
        config.telefono = telefono
        config.save()

        messages.success(request, "Configuración actualizada correctamente.")
        return redirect("perfil_empresa")

    return render(request, "perfil_empresa.html", { "config": config })


# -------------------------
#  CERRAR SESIÓN
# -------------------------
@login_required
def salir(request):
    logout(request)
    messages.success(request, "Sesión cerrada correctamente.")
    return redirect('login')


# -------------------------
#  REGISTRO USUARIO
# -------------------------
def registro_usuario(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            usuario = form.save()
            login(request, usuario)
            messages.success(request, "Usuario creado correctamente.")
            return redirect('index')
        else:
            messages.error(request, "Corrige los errores del formulario.")
    else:
        form = UserCreationForm()

    return render(request, 'registro.html', {'form': form})

@login_required
def editar_presupuesto(request, pk):
    presupuesto = get_object_or_404(Presupuesto, pk=pk, usuario=request.user)
    detalles = presupuesto.detalles.all()
    return render(request, 'editar_presupuesto.html', {
        'presupuesto': presupuesto,
        'detalles': detalles
    })
