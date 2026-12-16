from django.conf import settings
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, F, FloatField, ExpressionWrapper
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.cache import never_cache
from .models import (
    Fornesador, Armazen, MateriaPrima, Transportasaun,
    Container, Operasional, Exportasaun, ExportasaunDetail,
    GastuExportasaun, RelatorioKustu
)
from .forms import (
    FornesadorForm, ArmazenForm, MateriaPrimaForm, TransportasaunForm,
    ContainerForm, OperasionalForm, ExportasaunForm, ExportasaunDetailForm,
    GastuExportasaunForm, RelatorioKustuForm, LoginForm
)
from decimal import Decimal


# ---- AUTHENTICATION ----
@never_cache
def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    next_url = request.POST.get('next') or request.GET.get('next', '')

    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                if next_url and url_has_allowed_host_and_scheme(
                    next_url,
                    allowed_hosts={request.get_host()},
                    require_https=request.is_secure(),
                ):
                    return redirect(next_url)
                return redirect('dashboard')
            form.add_error(None, 'Invalid username or password. Please try again.')
    else:
        form = LoginForm()

    return render(request, 'core/login.html', {'form': form, 'next': next_url})


@never_cache
def logout_view(request):
    if request.method == 'POST':
        logout(request)
        messages.success(request, 'You have been logged out successfully.')
        response = redirect('login')
        response.delete_cookie(
            settings.SESSION_COOKIE_NAME,
            path=settings.SESSION_COOKIE_PATH,
            domain=settings.SESSION_COOKIE_DOMAIN,
            samesite=settings.SESSION_COOKIE_SAMESITE,
        )
        return response
    if request.user.is_authenticated:
        return redirect('dashboard')
    return redirect('login')


@login_required
def dashboard(request):
    # Summary stats
    total_fornesador = Fornesador.objects.count()
    total_armazen = Armazen.objects.count()
    total_exportasaun = Exportasaun.objects.count()
    total_container = Container.objects.count()

    # Total materia prima kustu
    mp_result = MateriaPrima.objects.annotate(
        kustu=ExpressionWrapper(F('kuantidade') * F('presu_perkilo'), output_field=FloatField())
    ).aggregate(total=Sum('kustu'))
    total_mp_kustu = mp_result['total'] or 0

    # Total stock (kg)
    stock_result = MateriaPrima.objects.aggregate(total=Sum('kuantidade'))
    total_stock = stock_result['total'] or 0

    # Total operasional
    total_op = sum(op.total_operasional() for op in Operasional.objects.all())

    # Total export gastu
    total_exp = sum(exp.total_gastu_export() for exp in Exportasaun.objects.all())

    # Recent records
    recent_kompra = MateriaPrima.objects.select_related('fornesador', 'armazen').order_by('-data_kompra')[:5]
    recent_export = Exportasaun.objects.order_by('-data_export')[:5]
    recent_operasional = Operasional.objects.order_by('-data')[:5]

    context = {
        'total_fornesador': total_fornesador,
        'total_armazen': total_armazen,
        'total_exportasaun': total_exportasaun,
        'total_container': total_container,
        'total_mp_kustu': total_mp_kustu,
        'total_stock': total_stock,
        'total_op': total_op,
        'total_exp': total_exp,
        'total_geral': total_mp_kustu + float(total_op) + float(total_exp),
        'recent_kompra': recent_kompra,
        'recent_export': recent_export,
        'recent_operasional': recent_operasional,
    }
    return render(request, 'core/dashboard.html', context)


# ---- FORNESADOR ----
@login_required
def fornesador_list(request):
    items = Fornesador.objects.all()
    return render(request, 'core/fornesador_list.html', {'items': items})

@login_required
def fornesador_create(request):
    form = FornesadorForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, 'Fornesador rejistadu ho susesu!')
        return redirect('fornesador_list')
    return render(request, 'core/form.html', {'form': form, 'title': 'Rejista Fornesador Foun', 'cancel_url': 'fornesador_list'})

@login_required
def fornesador_edit(request, pk):
    obj = get_object_or_404(Fornesador, pk=pk)
    form = FornesadorForm(request.POST or None, instance=obj)
    if form.is_valid():
        form.save()
        messages.success(request, 'Fornesador atualizu ho susesu!')
        return redirect('fornesador_list')
    return render(request, 'core/form.html', {'form': form, 'title': 'Edita Fornesador', 'cancel_url': 'fornesador_list'})

@login_required
def fornesador_delete(request, pk):
    obj = get_object_or_404(Fornesador, pk=pk)
    if request.method == 'POST':
        obj.delete()
        messages.success(request, 'Fornesador hasai ho susesu!')
        return redirect('fornesador_list')
    return render(request, 'core/confirm_delete.html', {'obj': obj, 'title': 'Hasai Fornesador', 'cancel_url': 'fornesador_list'})


# ---- ARMAZEN ----
@login_required
def armazen_list(request):
    items = Armazen.objects.all()
    return render(request, 'core/armazen_list.html', {'items': items})

@login_required
def armazen_create(request):
    form = ArmazenForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, 'Armazen rejistadu ho susesu!')
        return redirect('armazen_list')
    return render(request, 'core/form.html', {'form': form, 'title': 'Rejista Armazen Foun', 'cancel_url': 'armazen_list'})

@login_required
def armazen_edit(request, pk):
    obj = get_object_or_404(Armazen, pk=pk)
    form = ArmazenForm(request.POST or None, instance=obj)
    if form.is_valid():
        form.save()
        messages.success(request, 'Armazen atualizu ho susesu!')
        return redirect('armazen_list')
    return render(request, 'core/form.html', {'form': form, 'title': 'Edita Armazen', 'cancel_url': 'armazen_list'})

@login_required
def armazen_delete(request, pk):
    obj = get_object_or_404(Armazen, pk=pk)
    if request.method == 'POST':
        obj.delete()
        messages.success(request, 'Armazen hasai ho susesu!')
        return redirect('armazen_list')
    return render(request, 'core/confirm_delete.html', {'obj': obj, 'title': 'Hasai Armazen', 'cancel_url': 'armazen_list'})


# ---- MATERIA PRIMA ----
@login_required
def materiaprima_list(request):
    items = MateriaPrima.objects.select_related('fornesador', 'armazen').all()
    total = sum(m.total_kustu() for m in items)
    return render(request, 'core/materiaprima_list.html', {'items': items, 'total': total})

@login_required
def materiaprima_create(request):
    form = MateriaPrimaForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, 'Kompra copra rejistadu ho susesu!')
        return redirect('materiaprima_list')
    return render(request, 'core/form.html', {'form': form, 'title': 'Rejista Kompra Copra', 'cancel_url': 'materiaprima_list'})

@login_required
def materiaprima_edit(request, pk):
    obj = get_object_or_404(MateriaPrima, pk=pk)
    form = MateriaPrimaForm(request.POST or None, instance=obj)
    if form.is_valid():
        form.save()
        messages.success(request, 'Kompra atualizu!')
        return redirect('materiaprima_list')
    return render(request, 'core/form.html', {'form': form, 'title': 'Edita Kompra Copra', 'cancel_url': 'materiaprima_list'})

@login_required
def materiaprima_delete(request, pk):
    obj = get_object_or_404(MateriaPrima, pk=pk)
    if request.method == 'POST':
        obj.delete()
        messages.success(request, 'Rekorde hasai!')
        return redirect('materiaprima_list')
    return render(request, 'core/confirm_delete.html', {'obj': obj, 'title': 'Hasai Kompra', 'cancel_url': 'materiaprima_list'})


# ---- TRANSPORTASAUN ----
@login_required
def transportasaun_list(request):
    items = Transportasaun.objects.all()
    return render(request, 'core/transportasaun_list.html', {'items': items})

@login_required
def transportasaun_create(request):
    form = TransportasaunForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, 'Transportasaun rejistadu!')
        return redirect('transportasaun_list')
    return render(request, 'core/form.html', {'form': form, 'title': 'Rejista Transportasaun', 'cancel_url': 'transportasaun_list'})

@login_required
def transportasaun_edit(request, pk):
    obj = get_object_or_404(Transportasaun, pk=pk)
    form = TransportasaunForm(request.POST or None, instance=obj)
    if form.is_valid():
        form.save()
        messages.success(request, 'Transportasaun atualizu!')
        return redirect('transportasaun_list')
    return render(request, 'core/form.html', {'form': form, 'title': 'Edita Transportasaun', 'cancel_url': 'transportasaun_list'})

@login_required
def transportasaun_delete(request, pk):
    obj = get_object_or_404(Transportasaun, pk=pk)
    if request.method == 'POST':
        obj.delete()
        messages.success(request, 'Rekorde hasai!')
        return redirect('transportasaun_list')
    return render(request, 'core/confirm_delete.html', {'obj': obj, 'title': 'Hasai Transportasaun', 'cancel_url': 'transportasaun_list'})


# ---- CONTAINER ----
@login_required
def container_list(request):
    items = Container.objects.all()
    return render(request, 'core/container_list.html', {'items': items})

@login_required
def container_create(request):
    form = ContainerForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, 'Container rejistadu!')
        return redirect('container_list')
    return render(request, 'core/form.html', {'form': form, 'title': 'Rejista Container', 'cancel_url': 'container_list'})

@login_required
def container_edit(request, pk):
    obj = get_object_or_404(Container, pk=pk)
    form = ContainerForm(request.POST or None, instance=obj)
    if form.is_valid():
        form.save()
        messages.success(request, 'Container atualizu!')
        return redirect('container_list')
    return render(request, 'core/form.html', {'form': form, 'title': 'Edita Container', 'cancel_url': 'container_list'})

@login_required
def container_delete(request, pk):
    obj = get_object_or_404(Container, pk=pk)
    if request.method == 'POST':
        obj.delete()
        messages.success(request, 'Container hasai!')
        return redirect('container_list')
    return render(request, 'core/confirm_delete.html', {'obj': obj, 'title': 'Hasai Container', 'cancel_url': 'container_list'})


# ---- OPERASIONAL ----
@login_required
def operasional_list(request):
    items = Operasional.objects.all()
    total = sum(op.total_operasional() for op in items)
    return render(request, 'core/operasional_list.html', {'items': items, 'total': total})

@login_required
def operasional_create(request):
    form = OperasionalForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, 'Gastu operasional rejistadu!')
        return redirect('operasional_list')
    return render(request, 'core/form.html', {'form': form, 'title': 'Rejista Gastu Operasional', 'cancel_url': 'operasional_list'})

@login_required
def operasional_edit(request, pk):
    obj = get_object_or_404(Operasional, pk=pk)
    form = OperasionalForm(request.POST or None, instance=obj)
    if form.is_valid():
        form.save()
        messages.success(request, 'Gastu operasional atualizu!')
        return redirect('operasional_list')
    return render(request, 'core/form.html', {'form': form, 'title': 'Edita Gastu Operasional', 'cancel_url': 'operasional_list'})

@login_required
def operasional_delete(request, pk):
    obj = get_object_or_404(Operasional, pk=pk)
    if request.method == 'POST':
        obj.delete()
        messages.success(request, 'Rekorde hasai!')
        return redirect('operasional_list')
    return render(request, 'core/confirm_delete.html', {'obj': obj, 'title': 'Hasai Operasional', 'cancel_url': 'operasional_list'})


# ---- EXPORTASAUN ----
@login_required
def exportasaun_list(request):
    items = Exportasaun.objects.all()
    return render(request, 'core/exportasaun_list.html', {'items': items})

@login_required
def exportasaun_detail_view(request, pk):
    obj = get_object_or_404(Exportasaun, pk=pk)
    detalhes = obj.detalhes.select_related('container', 'transportasaun').all()
    try:
        gastu = obj.gastuexportasaun
    except Exception:
        gastu = None
    return render(request, 'core/exportasaun_detail.html', {'obj': obj, 'detalhes': detalhes, 'gastu': gastu})

@login_required
def exportasaun_create(request):
    form = ExportasaunForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, 'Exportasaun rejistadu!')
        return redirect('exportasaun_list')
    return render(request, 'core/form.html', {'form': form, 'title': 'Rejista Exportasaun', 'cancel_url': 'exportasaun_list'})

@login_required
def exportasaun_edit(request, pk):
    obj = get_object_or_404(Exportasaun, pk=pk)
    form = ExportasaunForm(request.POST or None, instance=obj)
    if form.is_valid():
        form.save()
        messages.success(request, 'Exportasaun atualizu!')
        return redirect('exportasaun_list')
    return render(request, 'core/form.html', {'form': form, 'title': 'Edita Exportasaun', 'cancel_url': 'exportasaun_list'})

@login_required
def exportasaun_delete(request, pk):
    obj = get_object_or_404(Exportasaun, pk=pk)
    if request.method == 'POST':
        obj.delete()
        messages.success(request, 'Exportasaun hasai!')
        return redirect('exportasaun_list')
    return render(request, 'core/confirm_delete.html', {'obj': obj, 'title': 'Hasai Exportasaun', 'cancel_url': 'exportasaun_list'})

@login_required
def gastu_exportasaun_create(request, exp_pk):
    exportasaun = get_object_or_404(Exportasaun, pk=exp_pk)
    try:
        gastu = exportasaun.gastuexportasaun
        form = GastuExportasaunForm(request.POST or None, instance=gastu)
    except Exception:
        form = GastuExportasaunForm(request.POST or None, initial={'exportasaun': exportasaun})
    if form.is_valid():
        obj = form.save(commit=False)
        obj.exportasaun = exportasaun
        obj.save()
        messages.success(request, 'Gastu exportasaun salva!')
        return redirect('exportasaun_detail', pk=exp_pk)
    return render(request, 'core/form.html', {'form': form, 'title': f'Gastu ba {exportasaun}', 'cancel_url': 'exportasaun_list'})

@login_required
def exportasaun_detail_add(request, exp_pk):
    exportasaun = get_object_or_404(Exportasaun, pk=exp_pk)
    form = ExportasaunDetailForm(request.POST or None)
    if form.is_valid():
        obj = form.save(commit=False)
        obj.exportasaun = exportasaun
        obj.save()
        messages.success(request, 'Detalhe adisiona!')
        return redirect('exportasaun_detail', pk=exp_pk)
    return render(request, 'core/form.html', {'form': form, 'title': f'Adisiona Container/Transporte ba {exportasaun}', 'cancel_url': 'exportasaun_list'})


# ---- RELATORIO ----
@login_required
def relatorio_list(request):
    items = RelatorioKustu.objects.all()
    return render(request, 'core/relatorio_list.html', {'items': items})

@login_required
def relatorio_create(request):
    form = RelatorioKustuForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, 'Relatorio kria!')
        return redirect('relatorio_list')
    return render(request, 'core/form.html', {'form': form, 'title': 'Kria Relatorio Kustu', 'cancel_url': 'relatorio_list'})

@login_required
def relatorio_detail_view(request, pk):
    obj = get_object_or_404(RelatorioKustu, pk=pk)
    mp = obj.total_materia_prima()
    op = obj.total_operasional()
    exp = obj.total_exportasaun()
    total = obj.total_geral()
    return render(request, 'core/relatorio_detail.html', {
        'obj': obj, 'mp': mp, 'op': op, 'exp': exp, 'total': total
    })

@login_required
def relatorio_delete(request, pk):
    obj = get_object_or_404(RelatorioKustu, pk=pk)
    if request.method == 'POST':
        obj.delete()
        messages.success(request, 'Relatorio hasai!')
        return redirect('relatorio_list')
    return render(request, 'core/confirm_delete.html', {'obj': obj, 'title': 'Hasai Relatorio', 'cancel_url': 'relatorio_list'})


# ---- GRAFIKU ----
import json
from decimal import Decimal

@login_required
def grafiku(request):
    from django.db.models import Sum, F, FloatField, ExpressionWrapper
    from collections import defaultdict

    # Gather all months that have any data
    months_set = set()
    for mp in MateriaPrima.objects.values_list('data_kompra', flat=True):
        months_set.add((mp.year, mp.month))
    for op in Operasional.objects.values_list('data', flat=True):
        months_set.add((op.year, op.month))
    for ex in Exportasaun.objects.values_list('data_export', flat=True):
        months_set.add((ex.year, ex.month))

    months_sorted = sorted(months_set)

    MONTH_PT = ['', 'Jan', 'Fev', 'Mar', 'Abr', 'Mai', 'Jun',
                'Jul', 'Ago', 'Set', 'Out', 'Nov', 'Dez']

    labels = [f"{MONTH_PT[m]}/{y}" for y, m in months_sorted]

    # Per-month aggregation
    mp_by_month = defaultdict(float)
    for mp in MateriaPrima.objects.all():
        k = (mp.data_kompra.year, mp.data_kompra.month)
        mp_by_month[k] += float(mp.total_kustu())

    op_by_month = defaultdict(float)
    for op in Operasional.objects.all():
        k = (op.data.year, op.data.month)
        op_by_month[k] += float(op.total_operasional())

    exp_gastu_by_month = defaultdict(float)
    income_by_month = defaultdict(float)
    for ex in Exportasaun.objects.all():
        k = (ex.data_export.year, ex.data_export.month)
        exp_gastu_by_month[k] += float(ex.total_gastu_export())
        income_by_month[k] += float(ex.receita)

    # Transport costs by month (via exportasaun_detail)
    transport_by_month = defaultdict(float)
    for d in ExportasaunDetail.objects.select_related('exportasaun', 'transportasaun').all():
        k = (d.exportasaun.data_export.year, d.exportasaun.data_export.month)
        transport_by_month[k] += float(d.transportasaun.kustu)

    # Build series
    data_mp = [round(mp_by_month.get(m, 0), 2) for m in months_sorted]
    data_op = [round(op_by_month.get(m, 0), 2) for m in months_sorted]
    data_exp_gastu = [round(exp_gastu_by_month.get(m, 0) + transport_by_month.get(m, 0), 2) for m in months_sorted]
    data_income = [round(income_by_month.get(m, 0), 2) for m in months_sorted]
    data_total_kustu = [round(data_mp[i] + data_op[i] + data_exp_gastu[i], 2) for i in range(len(months_sorted))]
    data_profit = [round(data_income[i] - data_total_kustu[i], 2) for i in range(len(months_sorted))]

    # Per MateriaPrima breakdown (for per-item chart)
    mp_items = []
    for mp in MateriaPrima.objects.select_related('fornesador').order_by('data_kompra'):
        mp_items.append({
            'label': f"{mp.fornesador.naran} ({mp.data_kompra})",
            'kuantidade': float(mp.kuantidade),
            'kustu': float(mp.total_kustu()),
            'presu': float(mp.presu_perkilo),
        })

    # Summary totals
    total_income = sum(data_income)
    total_kustu = sum(data_total_kustu)
    total_profit = sum(data_profit)
    total_mp = sum(data_mp)
    total_op = sum(data_op)
    total_exp_gastu = sum(data_exp_gastu)

    context = {
        'labels': json.dumps(labels),
        'data_mp': json.dumps(data_mp),
        'data_op': json.dumps(data_op),
        'data_exp_gastu': json.dumps(data_exp_gastu),
        'data_income': json.dumps(data_income),
        'data_total_kustu': json.dumps(data_total_kustu),
        'data_profit': json.dumps(data_profit),
        'mp_items': json.dumps(mp_items),
        'total_income': total_income,
        'total_kustu': total_kustu,
        'total_profit': total_profit,
        'total_mp': total_mp,
        'total_op': total_op,
        'total_exp_gastu': total_exp_gastu,
    }
    return render(request, 'core/grafiku.html', context)
