from django.urls import path
from . import views

urlpatterns = [
    # URL patterns for Petani
    path('', views.petani_list, name='petani_list'),
    path('tambah/', views.tambah_petani, name='tambah_petani'),
    path('edit/<int:id>/', views.edit_petani, name='edit_petani'),
    path('hapus/<int:id>/', views.hapus_petani, name='hapus_petani'),
    
    # URL patterns for COA
    path('coa/', views.data_coa, name='coa'),
]