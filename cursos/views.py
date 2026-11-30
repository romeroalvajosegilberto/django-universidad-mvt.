from django.shortcuts import render, get_object_or_404, redirect
from .models import Curso, Profesor
from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from .forms import CursoForm
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.contrib.messages.views import SuccessMessageMixin
from django.contrib.auth.views import LoginView
from .models import Estudiante
from .forms import EstudianteForm
from django.db.models import Q
from django.views.generic import ListView
from .models import Curso
from .models import Estudiante




# Create your views here.

# 1. Vista para listar todos los cursos
class CursoListView(ListView):
    model = Curso
    template_name = 'cursos/lista.html'
    context_object_name = 'cursos'
    paginate_by = 6  # Muestra 6 registros por página

    def get_queryset(self):
        queryset = super().get_queryset()
        query = self.request.GET.get('q')  # Captura el parámetro ?q= de la URL
        if query:
            # Filtra por nombre del curso OR código OR nombre del profesor
            queryset = queryset.filter(
                Q(nombre__icontains=query) | 
                Q(codigo__icontains=query) | 
                Q(profesor__nombre__icontains=query)
            )
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Envía el término buscado a la plantilla para conservar el texto en el input
        context['query'] = self.request.GET.get('q', '')
        return context
# 2. Vista para ver el detalle de un curso específico
class CursoDetailView(DetailView):
    model = Curso
    template_name = 'cursos/detalle.html'
    context_object_name = 'curso'

class CursoCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    model = Curso
    form_class = CursoForm
    template_name = 'cursos/formulario.html'
    success_url = reverse_lazy('web_lista_cursos')
    success_message = "¡El curso '%(nombre)s' fue creado exitosamente!"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['titulo'] = 'Crear Nuevo Curso (CBV)'
        return context

class CursoUpdateView(LoginRequiredMixin, SuccessMessageMixin, UpdateView):
    model = Curso
    form_class = CursoForm
    template_name = 'cursos/formulario.html'
    success_url = reverse_lazy('web_lista_cursos')
    success_message = "¡El curso '%(nombre)s' fue actualizado correctamente!"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['titulo'] = f'Editar Curso: {self.object.nombre}'
        return context

class CursoDeleteView(LoginRequiredMixin, DeleteView):
    model = Curso
    template_name = 'cursos/curso_confirm_delete.html'
    success_url = reverse_lazy('web_lista_cursos')
    context_object_name = 'curso'

    def delete(self, request, *args, **kwargs):
        curso = self.get_object()
        messages.warning(self.request, f"El curso '{curso.nombre}' fue eliminado del sistema.")
        return super().delete(request, *args, **kwargs)


class ProfesorDetailView(DetailView):
    model = Profesor
    template_name = 'cursos/profesor_detalle.html'
    context_object_name = 'profesor'

class ProfesorListView(ListView):
    model = Profesor
    template_name = 'cursos/profesores_lista.html'
    context_object_name = 'profesores'
    paginate_by = 3  # <-- Define un máximo de 3 profesores por página

class CustomLoginView(LoginView):
    template_name = 'registration/login.html'

    def form_valid(self, form):
        user = form.get_user()
        # Genera el mensaje flash de bienvenida al autenticarse
        messages.info(self.request, f"¡Bienvenido de nuevo, {user.username}!")
        return super().form_valid(form)

# 1. LISTA DE ESTUDIANTES (Paginada)
class EstudianteListView(ListView):
    model = Estudiante
    template_name = 'cursos/estudiantes_lista.html'
    context_object_name = 'estudiantes'
    paginate_by = 5

    def get_queryset(self):
        queryset = super().get_queryset()
        query = self.request.GET.get('q')
        if query:
            queryset = queryset.filter(
                Q(nombre__icontains=query) |
                Q(apellido__icontains=query) |
                Q(matricula__icontains=query)
            )
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['query'] = self.request.GET.get('q', '')
        return context

# 2. DETALLE DE ESTUDIANTE
class EstudianteDetailView(DetailView):
    model = Estudiante
    template_name = 'cursos/estudiante_detalle.html'
    context_object_name = 'estudiante'

# 3. CREAR ESTUDIANTE (Protegido + Mensaje Flash)
class EstudianteCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    model = Estudiante
    form_class = EstudianteForm
    template_name = 'cursos/estudiante_formulario.html'
    success_url = reverse_lazy('web_lista_estudiantes')
    success_message = "¡El estudiante '%(nombre)s %(apellido)s' fue registrado con éxito!"

# 4. EDITAR ESTUDIANTE
class EstudianteUpdateView(LoginRequiredMixin, SuccessMessageMixin, UpdateView):
    model = Estudiante
    form_class = EstudianteForm
    template_name = 'cursos/estudiante_formulario.html'
    success_url = reverse_lazy('web_lista_estudiantes')
    success_message = "¡Los datos del estudiante '%(nombre)s' fueron actualizados correctamente!"

# 5. ELIMINAR ESTUDIANTE
class EstudianteDeleteView(LoginRequiredMixin, DeleteView):
    model = Estudiante
    template_name = 'cursos/estudiante_confirm_delete.html'
    success_url = reverse_lazy('web_lista_estudiantes')
    context_object_name = 'estudiante'

    def delete(self, request, *args, **kwargs):
        estudiante = self.get_object()
        messages.warning(self.request, f"El estudiante '{estudiante.nombre} {estudiante.apellido}' fue eliminado.")
        return super().delete(request, *args, **kwargs)

def inscribir_estudiante(request, estudiante_id):
    if request.method == 'POST':
        curso_id = request.POST.get('curso_id')
        estudiante = get_object_or_404(Estudiante, pk=estudiante_id)
        curso = get_object_or_404(Curso, pk=curso_id)
        curso.estudiantes.add(estudiante)
        messages.success(request, f"¡{estudiante.nombre} fue inscrito en {curso.nombre}!")
        return redirect('web_detalle_estudiante', pk=estudiante.id)

