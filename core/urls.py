from django.urls import path
from . import views

urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('', views.dashboard, name='dashboard'),

    # Fornesador
    path('fornesador/', views.fornesador_list, name='fornesador_list'),
    path('fornesador/foun/', views.fornesador_create, name='fornesador_create'),
    path('fornesador/<int:pk>/edita/', views.fornesador_edit, name='fornesador_edit'),
    path('fornesador/<int:pk>/hasai/', views.fornesador_delete, name='fornesador_delete'),

    # Armazen
    path('armazen/', views.armazen_list, name='armazen_list'),
    path('armazen/foun/', views.armazen_create, name='armazen_create'),
    path('armazen/<int:pk>/edita/', views.armazen_edit, name='armazen_edit'),
    path('armazen/<int:pk>/hasai/', views.armazen_delete, name='armazen_delete'),

    # Materia Prima
    path('materia-prima/', views.materiaprima_list, name='materiaprima_list'),
    path('materia-prima/foun/', views.materiaprima_create, name='materiaprima_create'),
    path('materia-prima/<int:pk>/edita/', views.materiaprima_edit, name='materiaprima_edit'),
    path('materia-prima/<int:pk>/hasai/', views.materiaprima_delete, name='materiaprima_delete'),

    # Transportasaun
    path('transportasaun/', views.transportasaun_list, name='transportasaun_list'),
    path('transportasaun/foun/', views.transportasaun_create, name='transportasaun_create'),
    path('transportasaun/<int:pk>/edita/', views.transportasaun_edit, name='transportasaun_edit'),
    path('transportasaun/<int:pk>/hasai/', views.transportasaun_delete, name='transportasaun_delete'),

    # Container
    path('container/', views.container_list, name='container_list'),
    path('container/foun/', views.container_create, name='container_create'),
    path('container/<int:pk>/edita/', views.container_edit, name='container_edit'),
    path('container/<int:pk>/hasai/', views.container_delete, name='container_delete'),

    # Operasional
    path('operasional/', views.operasional_list, name='operasional_list'),
    path('operasional/foun/', views.operasional_create, name='operasional_create'),
    path('operasional/<int:pk>/edita/', views.operasional_edit, name='operasional_edit'),
    path('operasional/<int:pk>/hasai/', views.operasional_delete, name='operasional_delete'),

    # Exportasaun
    path('exportasaun/', views.exportasaun_list, name='exportasaun_list'),
    path('exportasaun/foun/', views.exportasaun_create, name='exportasaun_create'),
    path('exportasaun/<int:pk>/', views.exportasaun_detail_view, name='exportasaun_detail'),
    path('exportasaun/<int:pk>/edita/', views.exportasaun_edit, name='exportasaun_edit'),
    path('exportasaun/<int:pk>/hasai/', views.exportasaun_delete, name='exportasaun_delete'),
    path('exportasaun/<int:exp_pk>/gastu/', views.gastu_exportasaun_create, name='gastu_exportasaun_create'),
    path('exportasaun/<int:exp_pk>/detalhe/foun/', views.exportasaun_detail_add, name='exportasaun_detail_add'),

    # Relatorio
    path('relatorio/', views.relatorio_list, name='relatorio_list'),
    path('relatorio/foun/', views.relatorio_create, name='relatorio_create'),
    path('relatorio/<int:pk>/', views.relatorio_detail_view, name='relatorio_detail'),
    path('relatorio/<int:pk>/hasai/', views.relatorio_delete, name='relatorio_delete'),

    # Grafiku
    path('grafiku/', views.grafiku, name='grafiku'),
]

    # Grafiku
    # (added below main list)
