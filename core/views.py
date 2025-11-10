from django.shortcuts import render
from django.urls import reverse_lazy
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView, CreateView, UpdateView, DeleteView

from .models import Medico, Paciente, Cita
from .forms import MedicoForm, PacienteForm, CitaForm

# Create your views here.

@login_required
def index(request):
    return render(request, 'index.html')

class MedicoList(LoginRequiredMixin, ListView):
    model = Medico
    template_name = 'medicos/list.html'
    context_object_name = 'items'

class MedicoCreate(LoginRequiredMixin, CreateView):
    model = Medico
    form_class = MedicoForm
    template_name = 'medicos/form.html'
    success_url = reverse_lazy('medico_list')
    def form_valid(self, form):
        messages.success(self.request, 'Médico creado correctamente.')
        return super().form_valid(form)

class MedicoUpdate(LoginRequiredMixin, UpdateView):
    model = Medico
    form_class = MedicoForm
    template_name = 'medicos/form.html'
    success_url = reverse_lazy('medico_list')
    def form_valid(self, form):
        messages.success(self.request, 'Médico actualizado correctamente.')
        return super().form_valid(form)

class MedicoDelete(LoginRequiredMixin, DeleteView):
    model = Medico
    template_name = 'confirm_delete.html'
    success_url = reverse_lazy('medico_list')
    def delete(self, request, *args, **kwargs):
        messages.success(self.request, 'Médico eliminado.')
        return super().delete(request, *args, **kwargs)
    


class PacienteList(LoginRequiredMixin, ListView):
    model = Paciente
    template_name = 'pacientes/list.html'
    context_object_name = 'items'

class PacienteCreate(LoginRequiredMixin, CreateView):
    model = Paciente
    form_class = PacienteForm
    template_name = 'pacientes/form.html'
    success_url = reverse_lazy('paciente_list')
    def form_valid(self, form):
        messages.success(self.request, 'Paciente creado correctamente.')
        return super().form_valid(form)

class PacienteUpdate(LoginRequiredMixin, UpdateView):
    model = Paciente
    form_class = PacienteForm
    template_name = 'pacientes/form.html'
    success_url = reverse_lazy('paciente_list')
    def form_valid(self, form):
        messages.success(self.request, 'Paciente actualizado correctamente.')
        return super().form_valid(form)

class PacienteDelete(LoginRequiredMixin, DeleteView):
    model = Paciente
    template_name = 'confirm_delete.html'
    success_url = reverse_lazy('paciente_list')
    def delete(self, request, *args, **kwargs):
        messages.success(self.request, 'Paciente eliminado.')
        return super().delete(request, *args, **kwargs)
    


class CitaList(LoginRequiredMixin, ListView):
    model = Cita
    template_name = 'citas/list.html'
    context_object_name = 'items'
    paginate_by = 20

class CitaCreate(LoginRequiredMixin, CreateView):
    model = Cita
    form_class = CitaForm
    template_name = 'citas/form.html'
    success_url = reverse_lazy('cita_list')
    def form_valid(self, form):
        messages.success(self.request, 'Cita registrada correctamente.')
        return super().form_valid(form)

class CitaUpdate(LoginRequiredMixin, UpdateView):
    model = Cita
    form_class = CitaForm
    template_name = 'citas/form.html'
    success_url = reverse_lazy('cita_list')
    def form_valid(self, form):
        messages.success(self.request, 'Cita actualizada correctamente.')
        return super().form_valid(form)

class CitaDelete(LoginRequiredMixin, DeleteView):
    model = Cita
    template_name = 'confirm_delete.html'
    success_url = reverse_lazy('cita_list')
    def delete(self, request, *args, **kwargs):
        messages.success(self.request, 'Cita eliminada.')
        return super().delete(request, *args, **kwargs)
    


from django.db.models import Q
from datetime import datetime

@login_required
def buscar_citas(request):
    qs = Cita.objects.select_related('paciente','medico').all()
    fecha = request.GET.get('fecha')
    medico_id = request.GET.get('medico')
    paciente_id = request.GET.get('paciente')

    if fecha:
        try:
            f = datetime.strptime(fecha, '%Y-%m-%d').date()
            qs = qs.filter(fecha_cita=f)
        except ValueError:
            messages.error(request, 'Fecha inválida.')

    if medico_id:
        qs = qs.filter(medico_id=medico_id)
    if paciente_id:
        qs = qs.filter(paciente_id=paciente_id)

    contexto = {
        'items': qs.order_by('fecha_cita','hora_cita'),
        'medicos': Medico.objects.all(),
        'pacientes': Paciente.objects.all(),
    }
    return render(request, 'citas/search.html', contexto)
