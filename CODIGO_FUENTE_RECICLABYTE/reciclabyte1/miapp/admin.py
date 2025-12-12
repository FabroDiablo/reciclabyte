from django.contrib import admin

from .models import Producto, Categoria  # 👈 Importa tus modelos

admin.site.register(Producto)
admin.site.register(Categoria)




# Register your models here.
