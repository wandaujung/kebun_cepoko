from django.urls import path
from . import views


urlpatterns = [

    # MODAL
    path(
        'modal-awal/',
        views.modal_awal,
        name='modal_awal'
    ),

    path(
        'modal-awal/edit/<int:id>/',
        views.edit_modal_awal,
        name='edit_modal_awal'
    ),

    path(
        'modal-awal/hapus/<int:id>/',
        views.hapus_modal_awal,
        name='hapus_modal_awal'
    ),


    # PEMBELIAN

    path(
        'pembelian/',
        views.pembelian,
        name='pembelian'
    ),

    path(
        'pembelian/edit/<int:id>/',
        views.edit_pembelian,
        name='edit_pembelian'
    ),

    path(
        'pembelian/hapus/<int:id>/',
        views.hapus_pembelian,
        name='hapus_pembelian'
    ),


    # PENJUALAN

    path(
        'penjualan/',
        views.penjualan,
        name='penjualan'
    ),

    path(
        'penjualan/edit/<int:id>/',
        views.edit_penjualan,
        name='edit_penjualan'
    ),

    path(
        'penjualan/hapus/<int:id>/',
        views.hapus_penjualan,
        name='hapus_penjualan'
    ),


    # LAPORAN

    path(
        'jurnal-umum/',
        views.jurnal_umum,
        name='jurnal_umum'
    ),

    path(
        'buku-besar/',
        views.buku_besar,
        name='buku_besar'
    ),
    
    path(
    'neraca-saldo/',
    views.neraca_saldo,
    name='neraca_saldo'
    ),
    
    path(
    'laba-rugi/',
    views.laba_rugi,
    name='laba_rugi'
    ),
    
    path(
    'neraca/',
    views.neraca,
    name='neraca'
    ),

    path(
    'arus-kas/',
    views.arus_kas,
    name='arus_kas'
    ),
    
    path( 'jurnal-penyesuaian/', views.jurnal_penyesuaian, name='jurnal_penyesuaian' ),
    
    path(
    'jurnal-penutup/',
    views.jurnal_penutup,
    name='jurnal_penutup'
    ),
    
    path(
    'jurnal-penutup/hapus/<str:tanggal>/',
    views.hapus_jurnal_penutup,
    name='hapus_jurnal_penutup'
    ),
    
    path(
    'neraca-setelah-penutupan/',
    views.neraca_setelah_penutupan,
    name='neraca_setelah_penutupan'
    ),
    
    path(
    'jurnal-penyesuaian/hapus/<int:pk>/',
    views.hapus_jurnal_penyesuaian,
    name='hapus_jurnal_penyesuaian'
    ),
    
    path('neraca-lajur/', views.neraca_lajur, name='neraca_lajur'),
    
    path('perubahan-modal/', views.perubahan_modal, name='perubahan_modal'),
    
    path('jurnal-pembalik/', views.jurnal_pembalik, name='jurnal_pembalik'),
    
    path(
    'neraca-saldo-setelah-penyesuaian/',
    views.neraca_saldo_setelah_penyesuaian,
    name='neraca_saldo_setelah_penyesuaian'
    ),
]