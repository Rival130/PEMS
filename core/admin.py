from django.contrib import admin
from .models import (
    Fornesador, Armazen, MateriaPrima, Transportasaun,
    Container, Operasional, Exportasaun, ExportasaunDetail,
    GastuExportasaun, RelatorioKustu
)


@admin.register(Fornesador)
class FornesadorAdmin(admin.ModelAdmin):
    list_display = ['naran', 'lokal', 'kontaktu', 'data_registu']
    search_fields = ['naran', 'lokal']
    list_filter = ['data_registu']


@admin.register(Armazen)
class ArmazenAdmin(admin.ModelAdmin):
    list_display = ['naran_armazen', 'lokal', 'kustu_konstrusaun', 'data_konstrusaun']
    search_fields = ['naran_armazen', 'lokal']


@admin.register(MateriaPrima)
class MateriaPrimaAdmin(admin.ModelAdmin):
    list_display = ['fornesador', 'armazen', 'data_kompra', 'kuantidade', 'presu_perkilo', 'get_total']
    list_filter = ['data_kompra', 'fornesador', 'armazen']
    search_fields = ['fornesador__naran']

    def get_total(self, obj):
        return f"${obj.total_kustu():,.2f}"
    get_total.short_description = "Total Kustu"


@admin.register(Transportasaun)
class TransportasaunAdmin(admin.ModelAdmin):
    list_display = ['tipo_transporte', 'descricao', 'kustu', 'data']
    list_filter = ['tipo_transporte', 'data']


@admin.register(Container)
class ContainerAdmin(admin.ModelAdmin):
    list_display = ['numero_container', 'kapasidade', 'kustu', 'data']
    search_fields = ['numero_container']


@admin.register(Operasional)
class OperasionalAdmin(admin.ModelAdmin):
    list_display = ['data', 'salariu_funsionario', 'alimentasaun_trabalhador', 'kombustivel', 'manutensaun_geral', 'get_total']
    list_filter = ['data']

    def get_total(self, obj):
        return f"${obj.total_operasional():,.2f}"
    get_total.short_description = "Total Operasional"


class ExportasaunDetailInline(admin.TabularInline):
    model = ExportasaunDetail
    extra = 1


class GastuExportasaunInline(admin.StackedInline):
    model = GastuExportasaun
    extra = 1


@admin.register(Exportasaun)
class ExportasaunAdmin(admin.ModelAdmin):
    list_display = ['destinasaun', 'data_export', 'total_volume', 'get_total_gastu']
    list_filter = ['data_export', 'destinasaun']
    inlines = [ExportasaunDetailInline, GastuExportasaunInline]

    def get_total_gastu(self, obj):
        return f"${obj.total_gastu_export():,.2f}"
    get_total_gastu.short_description = "Total Gastu"


@admin.register(RelatorioKustu)
class RelatorioKustuAdmin(admin.ModelAdmin):
    list_display = ['data_inicio', 'data_fim', 'get_total_mp', 'get_total_op', 'get_total_exp', 'get_total_geral']

    def get_total_mp(self, obj):
        return f"${obj.total_materia_prima():,.2f}"
    get_total_mp.short_description = "Materia Prima"

    def get_total_op(self, obj):
        return f"${obj.total_operasional():,.2f}"
    get_total_op.short_description = "Operasional"

    def get_total_exp(self, obj):
        return f"${obj.total_exportasaun():,.2f}"
    get_total_exp.short_description = "Exportasaun"

    def get_total_geral(self, obj):
        return f"${obj.total_geral():,.2f}"
    get_total_geral.short_description = "Total Geral"
