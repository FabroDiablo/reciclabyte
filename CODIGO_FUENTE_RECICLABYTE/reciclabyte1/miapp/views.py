from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.views.generic import ListView
from .models import Categoria, Producto, Carrito, CarritoItem, Venta, DetalleVenta
from .forms import ProductoForm, ProductoUpdateForm, ProductoDeleteForm, CategoriaForm
from django.contrib.auth import login
from .forms import RegistroForm
from django.contrib.auth import logout
from django.shortcuts import redirect
from django.contrib.auth.models import Group
from django.contrib.auth.decorators import permission_required

# ============================
# HOME
# ============================
def home(request):
    return render(request, 'miapp/home.html')

#view de acerca de
def contacto(request):
    return render(request, "miapp/contacto.html")


# ============================
# LISTA DE PRODUCTOS
# ============================
def lista_productos(request):
    productos = Producto.objects.all()
    return render(request, 'miapp/lista_productos.html', {'productos': productos})


# ============================
# DETALLE DEL PRODUCTO
# ============================
def detalle_producto(request, pk):
    producto = get_object_or_404(Producto, pk=pk)
    return render(request, 'miapp/detalle_producto.html', {'producto': producto})


# ============================
# AGREGAR AL CARRITO
# ============================
@login_required
def agregar_carrito(request, producto_id):
    producto = get_object_or_404(Producto, pk=producto_id)

    carrito, creado = Carrito.objects.get_or_create(usuario=request.user)

    item, item_creado = CarritoItem.objects.get_or_create(
        carrito=carrito,
        producto=producto,
    )

    if not item_creado:
        item.cantidad += 1  # solo sumar si ya existía

    item.save()

    return redirect('ver_carrito')

#aumentar carrito
@login_required
def aumentar_cantidad(request, item_id):
    item = get_object_or_404(CarritoItem, id=item_id, carrito__usuario=request.user)
    item.cantidad += 1
    item.save()
    return redirect('ver_carrito')

#disminuir carrito
@login_required
def disminuir_cantidad(request, item_id):
    item = get_object_or_404(CarritoItem, id=item_id, carrito__usuario=request.user)

    if item.cantidad > 1:
        item.cantidad -= 1
        item.save()
    else:
        item.delete()

    return redirect('ver_carrito')



# ============================
# VER CARRITO
# ============================
@login_required
def ver_carrito(request):
    carrito = Carrito.objects.filter(usuario=request.user).first()
    return render(request, 'miapp/ver_carrito.html', {'carrito': carrito})


# ============================
# ELIMINAR ITEM DEL CARRITO
# ============================
@login_required
def eliminar_item(request, item_id):
    item = get_object_or_404(CarritoItem, id=item_id, carrito__usuario=request.user)
    item.delete()
    return redirect('ver_carrito')


# ============================
# CHECKOUT (REGISTRAR VENTA)
# ============================
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import Carrito, CarritoItem, Venta, DetalleVenta

@login_required
def checkout(request):
    # 1. Obtener el carrito del usuario
    carrito, creado = Carrito.objects.get_or_create(usuario=request.user)
    items = carrito.items.all()

    if not items:
        return redirect('ver_carrito')

    # 2. Crear la Venta
    venta = Venta.objects.create(
        usuario=request.user,
        total=carrito.total
    )

    # 3. Crear los Detalles de venta (uno por cada producto del carrito)
    for item in items:
        DetalleVenta.objects.create(
            venta=venta,
            producto=item.producto,
            cantidad=item.cantidad,
            precio_unitario=item.producto.precio
        )

        # Reducir el stock del producto
        item.producto.stock -= item.cantidad
        item.producto.save()

    # 4. Vaciar el carrito
    items.delete()

    # 5. Redirigir a la página de detalles de la venta
    return redirect('detalle_venta', venta_id=venta.id)

# vista detalle venta:
@login_required
def detalle_venta(request, venta_id):
    venta = Venta.objects.get(id=venta_id, usuario=request.user)
    detalles = venta.detalles.all()

    return render(request, 'miapp/detalle_venta.html', {
        'venta': venta,
        'detalles': detalles
    })

# vista crear producto
@permission_required('miapp.add_producto')
def crear_producto(request):
    if request.method == "POST":
        form = ProductoForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('lista_productos')
    else:
        form = ProductoForm()

    return render(request, "miapp/crear_producto.html", {"form": form})


# ============================================
# EDITAR PRODUCTO
# ============================================
@login_required
def editar_producto(request, pk):
    producto = get_object_or_404(Producto, pk=pk)

    if request.method == "POST":
        form = ProductoUpdateForm(request.POST, request.FILES, instance=producto)
        if form.is_valid():
            form.save()
            return redirect('lista_productos')
    else:
        form = ProductoUpdateForm(instance=producto)

    return render(request, 'miapp/editar_producto.html', {'form': form, 'producto': producto})


# ============================================
# ELIMINAR PRODUCTO
# ============================================
@login_required
def eliminar_producto(request, pk):
    producto = get_object_or_404(Producto, pk=pk)

    if request.method == "POST":
        form = ProductoDeleteForm(request.POST)
        if form.is_valid():
            producto.delete()
            return redirect('lista_productos')
    else:
        form = ProductoDeleteForm()

    return render(request, 'miapp/eliminar_producto.html', {
        'form': form,
        'producto': producto
    })

# modulo para el registros de los usuarios

def register(request):
    if request.method == 'POST':
        form = RegistroForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)

            # Guardar la contraseña correctamente
            user.set_password(form.cleaned_data['password'])
            user.save()

            # 👉 ASIGNAR AUTOMÁTICAMENTE AL GRUPO CLIENTE
            grupo_cliente = Group.objects.get(name="Cliente")
            user.groups.add(grupo_cliente)

            # Iniciar sesión automáticamente
            login(request, user)

            # Redirigir al home
            return redirect('/')
    else:
        form = RegistroForm()

    return render(request, 'miapp/register.html', {'form': form})

def logout_usuario(request):
    logout(request)
    return redirect('login')    #modulo para que pueda cerrar sesion y me redirija al login

@permission_required('miapp.add_categoria')
def crear_categoria(request):
    if request.method == "POST":
        form = CategoriaForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('lista_categorias')
    else:
        form = CategoriaForm()

    return render(request, "miapp/crear_categoria.html", {"form": form})




@login_required
def lista_categorias(request):
    categorias = Categoria.objects.all()
    return render(request, 'miapp/lista_categorias.html', {'categorias': categorias})


# vista del peril:
@login_required
def perfil(request):
    perfil = request.user.perfil
    return render(request, "miapp/perfil.html", {"perfil": perfil})
# Create your views here.
