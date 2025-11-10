from django import forms
from .models import Medico, Paciente, Cita
from datetime import date
from django.core.exceptions import ValidationError

class MedicoForm(forms.ModelForm):
    class Meta:
        model = Medico
        fields = ['nombre_completo', 'rut', 'especialidad', 'correo', 'telefono']

    def clean_nombre_completo(self):
        return self.cleaned_data['nombre_completo'].strip()

    def clean(self):
        cleaned = super().clean()
        return cleaned


class PacienteForm(forms.ModelForm):
    class Meta:
        model = Paciente
        fields = ['nombre_completo', 'rut', 'fecha_nacimiento', 'sexo', 'telefono']

    def clean_fecha_nacimiento(self):
        f = self.cleaned_data['fecha_nacimiento']
        if f >= date.today():
            raise ValidationError('La fecha de nacimiento debe ser anterior a hoy.')
        return f


class CitaForm(forms.ModelForm):
    class Meta:
        model = Cita
        fields = ['paciente', 'medico', 'especialidad', 'fecha_cita', 'hora_cita', 'observaciones']
        widgets = {
            'fecha_cita': forms.DateInput(attrs={'type':'date'}),
            'hora_cita': forms.TimeInput(attrs={'type':'time'}),
        }

    def clean_especialidad(self):
        esp = self.cleaned_data.get('especialidad')
        med = self.cleaned_data.get('medico')
        if med and esp and med.especialidad != esp:
            raise ValidationError('La especialidad debe coincidir con la del médico.')
        return esp

    def clean_fecha_cita(self):
        f = self.cleaned_data['fecha_cita']
        if f < date.today():
            raise ValidationError('La fecha no puede ser anterior a hoy.')
        return f

    def clean(self):
        cleaned = super().clean()
        pac = cleaned.get('paciente')
        esp = cleaned.get('especialidad')
        f = cleaned.get('fecha_cita')
        h = cleaned.get('hora_cita')
        med = cleaned.get('medico')

        if med and f and h:
            from .models import Cita
            if Cita.objects.filter(medico=med, fecha_cita=f, hora_cita=h).exclude(pk=self.instance.pk).exists():
                raise ValidationError('El médico ya tiene una cita en ese horario.')

        if pac and esp and f:
            from .models import Cita
            if Cita.objects.filter(paciente=pac, fecha_cita=f, especialidad=esp).exclude(pk=self.instance.pk).exists():
                raise ValidationError('El paciente ya tiene una cita ese día en la misma especialidad.')
        return cleaned
