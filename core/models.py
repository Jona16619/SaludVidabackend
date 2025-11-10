from django.db import models
from django.core.exceptions import ValidationError
from datetime import date, datetime

# Create your models here.

def validar_nombre_completo(value: str):
    partes = [p for p in value.strip().split() if p]
    if len(partes) < 2 or any(len(p) < 3 for p in partes):
        raise ValidationError('El nombre debe tener al menos dos palabras, cada una de 3 letras como mínimo.')

def limpiar_rut(rut: str):
    return rut.replace('.', '').replace('-', '').upper()

def validar_rut_chileno(value: str):
    rut = value.upper().replace('.', '')
    if '-' not in rut:
        raise ValidationError('RUT inválido: falta guion.')
    cuerpo, dv = rut.split('-')
    if not cuerpo.isdigit():
        raise ValidationError('RUT inválido.')
    suma = 0
    mult = 2
    for d in reversed(cuerpo):
        suma += int(d) * mult
        mult = 2 if mult == 7 else mult + 1
    resto = 11 - (suma % 11)
    dv_calc = '0' if resto == 11 else 'K' if resto == 10 else str(resto)
    if dv_calc != dv:
        raise ValidationError('RUT inválido.')


class Medico(models.Model):
    nombre_completo = models.CharField(max_length=120, validators=[validar_nombre_completo])
    rut = models.CharField(max_length=12, unique=True, validators=[validar_rut_chileno], help_text="Formato: 12.345.678-9")
    especialidad = models.CharField(max_length=60)
    correo = models.EmailField(max_length=191, unique=True)  
    telefono = models.CharField(max_length=20, blank=True)

    def __str__(self):
        return f'{self.nombre_completo} ({self.especialidad})'


class Paciente(models.Model):
    nombre_completo = models.CharField(max_length=120, validators=[validar_nombre_completo])
    rut = models.CharField(max_length=12, unique=True, validators=[validar_rut_chileno])
    fecha_nacimiento = models.DateField()
    SEXO_CHOICES = [('M','Masculino'), ('F','Femenino'), ('O','Otro')]
    sexo = models.CharField(max_length=1, choices=SEXO_CHOICES)
    telefono = models.CharField(max_length=20, blank=True)

    def __str__(self):
        return self.nombre_completo


class Cita(models.Model):
    paciente = models.ForeignKey(Paciente, on_delete=models.CASCADE)
    medico = models.ForeignKey(Medico, on_delete=models.CASCADE)
    especialidad = models.CharField(max_length=60)
    fecha_cita = models.DateField()
    hora_cita = models.TimeField()
    observaciones = models.TextField(blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['medico', 'fecha_cita', 'hora_cita'], name='uniq_medico_horario'),
        ]

    def clean(self):
        if self.fecha_cita and self.fecha_cita < date.today():
            raise ValidationError({'fecha_cita': 'La fecha no puede ser anterior al día de hoy.'})
        if self.medico and self.especialidad and self.medico.especialidad != self.especialidad:
            raise ValidationError({'especialidad': 'La especialidad debe coincidir con la del médico seleccionado.'})
        if self.paciente and self.fecha_cita and self.especialidad:
            existe = Cita.objects.exclude(pk=self.pk).filter(
                paciente=self.paciente,
                fecha_cita=self.fecha_cita,
                especialidad=self.especialidad
            ).exists()
            if existe:
                raise ValidationError('El paciente ya tiene una cita ese día en la misma especialidad.')

    def __str__(self):
        return f'Cita #{self.pk} - {self.paciente} con {self.medico} el {self.fecha_cita} {self.hora_cita}'
