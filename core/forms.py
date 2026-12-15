from django import forms
from .models import (
    Fornesador, Armazen, MateriaPrima, Transportasaun,
    Container, Operasional, Exportasaun, ExportasaunDetail,
    GastuExportasaun, RelatorioKustu
)


class BaseForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'
            if isinstance(field.widget, forms.Select):
                field.widget.attrs['class'] = 'form-select'
            if isinstance(field.widget, forms.DateInput):
                field.widget.attrs['type'] = 'date'
            if isinstance(field.widget, forms.Textarea):
                field.widget.attrs['rows'] = 3


class FornesadorForm(BaseForm):
    class Meta:
        model = Fornesador
        fields = '__all__'
        widgets = {'data_registu': forms.DateInput(attrs={'type': 'date'})}


class ArmazenForm(BaseForm):
    class Meta:
        model = Armazen
        fields = '__all__'
        widgets = {'data_konstrusaun': forms.DateInput(attrs={'type': 'date'})}


class MateriaPrimaForm(BaseForm):
    class Meta:
        model = MateriaPrima
        fields = '__all__'
        widgets = {'data_kompra': forms.DateInput(attrs={'type': 'date'})}


class TransportasaunForm(BaseForm):
    class Meta:
        model = Transportasaun
        fields = '__all__'
        widgets = {'data': forms.DateInput(attrs={'type': 'date'})}


class ContainerForm(BaseForm):
    class Meta:
        model = Container
        fields = '__all__'
        widgets = {'data': forms.DateInput(attrs={'type': 'date'})}


class OperasionalForm(BaseForm):
    class Meta:
        model = Operasional
        fields = '__all__'
        widgets = {'data': forms.DateInput(attrs={'type': 'date'})}


class ExportasaunForm(BaseForm):
    class Meta:
        model = Exportasaun
        fields = '__all__'
        widgets = {'data_export': forms.DateInput(attrs={'type': 'date'})}



class ExportasaunDetailForm(BaseForm):
    class Meta:
        model = ExportasaunDetail
        fields = ['container', 'transportasaun']


class GastuExportasaunForm(BaseForm):
    class Meta:
        model = GastuExportasaun
        fields = ['lisensa_export', 'kustu_lisensa', 'dokumentos', 'taxa_alfandega', 'inspeksaun_qualidade']


class RelatorioKustuForm(BaseForm):
    class Meta:
        model = RelatorioKustu
        fields = '__all__'
        widgets = {
            'data_inicio': forms.DateInput(attrs={'type': 'date'}),
            'data_fim': forms.DateInput(attrs={'type': 'date'}),
        }
