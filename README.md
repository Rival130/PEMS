# SISTEMA GESTÃO PRODUSAUN NO EXPORTASAUN
Production and Export Management System (PEMS) mak sistema web ne'ebé dezenvolve atu jere no monitoriza prosesu produsaun, kontrolu stock, jestaun produtu, no prosesu esportasaun ho efisiénsia, organizadu no integradu iha plataforma ida.
## Oinsa Hahu Sistema?

### 1. Install Dependencias
```bash
pip install django
```

### 2. Halo Migrasaun Database
```bash
cd copra_system
python manage.py migrate
```

### 3. Kria Admin User (Se Seidauk)
```bash
python manage.py createsuperuser
```
- Username: admin
- Password: (imi nia password)

### 4. Hahu Server
```bash
python manage.py runserver
```

### 5. Loke Browser
- **Sistema:** http://localhost:8000
- **Admin Panel:** http://localhost:8000/admin

---

## Login Admin (Dadus Amostra)
- **Username:** admin
- **Password:** admin123

---

## Estrutura Menu Sistema

| Menu | Funsaun |
|------|---------|
| Dashboard | Haree rezumu kustu no estatistika |
| Fornesador | Rejista no jestaun fornesador copra |
| Armazen | Rejista no jestaun armazen |
| Materia Prima | Regista kompra copra husi fornesador |
| Gastu Operasional | Regista salariu, alimentasaun, kombustivel, manutensaun |
| Transportasaun | Regista gastu transporte |
| Container | Rejista container ba exportasaun |
| Exportasaun | Rejista no haree detalhe exportasaun |
| Relatorio Kustu | Halo relatorio kustu ba periodu |

---

## Estrutura Database

```
fornesador ──┐
             ├──> materia_prima <──── armazen
transportasaun ──┐
                 ├──> exportasaun_detail <──> exportasaun <──> gastu_exportasaun
container ───────┘
```

## Teknolojia
- **Backend:** Django 4.x
- **Database:** SQLite3
- **Frontend:** Bootstrap 5 + Custom CSS
- **Lian:** Tetum / Portuges
