from django.contrib import admin
from django.urls import include, path
from django.shortcuts import redirect

urlpatterns = [
    # HOME → redirect ke login
    path('', lambda request: redirect('/login/')),

    # ADMIN
    path('admin/', admin.site.urls),

    # LOGIN / AUTH
    path('login/', include('accounts.urls')),

    # DASHBOARD (BARU)
    path('dashboard/', include('dashboard.urls')),

    # MASTER DATA
    path('petani/', include('masterdata.urls')),

    # TRANSAKSI
    path('transaksi/', include('transaksi.urls')),
]