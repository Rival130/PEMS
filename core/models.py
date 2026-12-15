from django.db import models
from django.utils import timezone


class Fornesador(models.Model):
    naran = models.CharField(max_length=200, verbose_name="Naran Fornesador")
    lokal = models.CharField(max_length=300, verbose_name="Lokal")
    kontaktu = models.CharField(max_length=100, verbose_name="Kontaktu")
    data_registu = models.DateField(default=timezone.now, verbose_name="Data Rejistrasaun")

    class Meta:
        verbose_name = "Fornesador"
        verbose_name_plural = "Fornesador Sira"
        ordering = ['-data_registu']

    def __str__(self):
        return self.naran

    def total_kompra(self):
        return sum(m.total_kustu() for m in self.materiaprima_set.all())


class Armazen(models.Model):
    naran_armazen = models.CharField(max_length=200, verbose_name="Naran Armazen")
    lokal = models.CharField(max_length=300, verbose_name="Lokal")
    kustu_konstrusaun = models.DecimalField(max_digits=15, decimal_places=2, verbose_name="Kustu Konstrusaun ($)")
    data_konstrusaun = models.DateField(verbose_name="Data Konstrusaun")

    class Meta:
        verbose_name = "Armazen"
        verbose_name_plural = "Armazen Sira"
        ordering = ['-data_konstrusaun']

    def __str__(self):
        return self.naran_armazen

    def total_stock(self):
        return sum(m.kuantidade for m in self.materiaprima_set.all())


class MateriaPrima(models.Model):
    fornesador = models.ForeignKey(Fornesador, on_delete=models.PROTECT, verbose_name="Fornesador")
    armazen = models.ForeignKey(Armazen, on_delete=models.PROTECT, verbose_name="Armazen")
    data_kompra = models.DateField(verbose_name="Data Kompra")
    kuantidade = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="Kuantidade (kg)")
    presu_perkilo = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Presu Por Kilo ($)")

    class Meta:
        verbose_name = "Materia Prima"
        verbose_name_plural = "Materia Prima Sira"
        ordering = ['-data_kompra']

    def __str__(self):
        return f"Kompra {self.kuantidade}kg husi {self.fornesador} - {self.data_kompra}"

    def total_kustu(self):
        return self.kuantidade * self.presu_perkilo


class Transportasaun(models.Model):
    TIPO_CHOICES = [
        ('terrestre', 'Terrestre'),
        ('maritimo', 'Maritimu'),
        ('aereo', 'Aereu'),
    ]
    tipo_transporte = models.CharField(max_length=50, choices=TIPO_CHOICES, verbose_name="Tipo Transporte")
    descricao = models.TextField(verbose_name="Deskrisaun")
    kustu = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="Kustu ($)")
    data = models.DateField(verbose_name="Data")

    class Meta:
        verbose_name = "Transportasaun"
        verbose_name_plural = "Transportasaun Sira"
        ordering = ['-data']

    def __str__(self):
        return f"{self.get_tipo_transporte_display()} - ${self.kustu} ({self.data})"


class Container(models.Model):
    numero_container = models.CharField(max_length=50, unique=True, verbose_name="Nu Container")
    kapasidade = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Kapasidade (kg)")
    kustu = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="Kustu ($)")
    data = models.DateField(verbose_name="Data")

    class Meta:
        verbose_name = "Container"
        verbose_name_plural = "Container Sira"
        ordering = ['-data']

    def __str__(self):
        return f"Container #{self.numero_container}"


class Operasional(models.Model):
    salariu_funsionario = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="Salariu Funsionario ($)")
    alimentasaun_trabalhador = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="Alimentasaun Trabalhador ($)")
    kombustivel = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="Kombustivel ($)")
    manutensaun_geral = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="Manutensaun Geral ($)")
    data = models.DateField(verbose_name="Data")

    class Meta:
        verbose_name = "Operasional"
        verbose_name_plural = "Operasional Sira"
        ordering = ['-data']

    def __str__(self):
        return f"Operasional {self.data}"

    def total_operasional(self):
        return (
            self.salariu_funsionario
            + self.alimentasaun_trabalhador
            + self.kombustivel
            + self.manutensaun_geral
        )


class Exportasaun(models.Model):
    data_export = models.DateField(verbose_name="Data Exportasaun")
    destinasaun = models.CharField(max_length=200, verbose_name="Destinasaun")
    total_volume = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="Total Volume (kg)")
    receita = models.DecimalField(max_digits=15, decimal_places=2, default=0, verbose_name="Receita / Income ($)")

    class Meta:
        verbose_name = "Exportasaun"
        verbose_name_plural = "Exportasaun Sira"
        ordering = ['-data_export']

    def __str__(self):
        return f"Exportasaun ba {self.destinasaun} - {self.data_export}"

    def total_gastu_export(self):
        try:
            return self.gastuexportasaun.total_export()
        except Exception:
            return 0


class ExportasaunDetail(models.Model):
    exportasaun = models.ForeignKey(Exportasaun, on_delete=models.CASCADE, related_name='detalhes', verbose_name="Exportasaun")
    container = models.ForeignKey(Container, on_delete=models.PROTECT, verbose_name="Container")
    transportasaun = models.ForeignKey(Transportasaun, on_delete=models.PROTECT, verbose_name="Transportasaun")

    class Meta:
        verbose_name = "Detalhe Exportasaun"
        verbose_name_plural = "Detalhe Exportasaun Sira"

    def __str__(self):
        return f"{self.exportasaun} | {self.container}"


class GastuExportasaun(models.Model):
    exportasaun = models.OneToOneField(Exportasaun, on_delete=models.CASCADE, verbose_name="Exportasaun")
    lisensa_export = models.CharField(max_length=100, verbose_name="Lisensa Exportasaun", blank=True)
    kustu_lisensa = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name="Kustu Lisensa ($)")
    dokumentos = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name="Dokumentus ($)")
    taxa_alfandega = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name="Taxa Alfandega ($)")
    inspeksaun_qualidade = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name="Inspeksaun Kualidade ($)")

    class Meta:
        verbose_name = "Gastu Exportasaun"
        verbose_name_plural = "Gastu Exportasaun Sira"

    def __str__(self):
        return f"Gastu ba {self.exportasaun}"

    def total_export(self):
        return (
            self.kustu_lisensa
            + self.dokumentos
            + self.taxa_alfandega
            + self.inspeksaun_qualidade
        )


class RelatorioKustu(models.Model):
    data_inicio = models.DateField(verbose_name="Data Inisiu")
    data_fim = models.DateField(verbose_name="Data Remata")
    nota = models.TextField(blank=True, verbose_name="Nota")

    class Meta:
        verbose_name = "Relatorio Kustu"
        verbose_name_plural = "Relatorio Kustu Sira"
        ordering = ['-data_fim']

    def __str__(self):
        return f"Relatorio: {self.data_inicio} to {self.data_fim}"

    def total_materia_prima(self):
        from django.db.models import Sum, F, FloatField, ExpressionWrapper
        result = MateriaPrima.objects.filter(
            data_kompra__gte=self.data_inicio,
            data_kompra__lte=self.data_fim
        ).annotate(
            kustu=ExpressionWrapper(F('kuantidade') * F('presu_perkilo'), output_field=FloatField())
        ).aggregate(total=Sum('kustu'))
        return result['total'] or 0

    def total_operasional(self):
        ops = Operasional.objects.filter(
            data__gte=self.data_inicio,
            data__lte=self.data_fim
        )
        total = sum(op.total_operasional() for op in ops)
        return total

    def total_exportasaun(self):
        exps = Exportasaun.objects.filter(
            data_export__gte=self.data_inicio,
            data_export__lte=self.data_fim
        )
        return sum(exp.total_gastu_export() for exp in exps)

    def total_geral(self):
        return float(self.total_materia_prima()) + float(self.total_operasional()) + float(self.total_exportasaun())
