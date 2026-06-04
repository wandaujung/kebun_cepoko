
from django.shortcuts import (
    render,
    redirect,
    get_object_or_404
)

from django.db.models import Sum
from collections import defaultdict

from .models import (
    ModalAwal,
    PembelianPersediaan,
    PenjualanJambu,
    JurnalUmum,
    StokBarang,
    JurnalPenyesuaian
)

from masterdata.models import (
    Petani,
    COA
)

from django.shortcuts import render
from transaksi.models import JurnalUmum
from datetime import date


# =================================
# HELPER AMBIL COA
# =================================

def akun(kode):
    print("AKUN DICARI =", kode)
    return COA.objects.get(
        kode=str(kode)
    )


# =================================
# SIMPAN JURNAL
# =================================

def buat_jurnal(
    tanggal,
    akun_obj,
    debit=0,
    kredit=0,
    ref=None,
    modal=None,
    pembelian=None,
    penjualan=None
):

    JurnalUmum.objects.create(

        modal_awal=modal,

        pembelian=pembelian,

        penjualan=penjualan,

        tanggal=tanggal,

        ref=ref,

        akun=akun_obj,

        keterangan=akun_obj.nama,

        debit=debit,

        kredit=kredit
    )


# =================================
# MODAL AWAL
# =================================

def modal_awal(request):

    if request.method == "POST":
        tanggal = request.POST["tanggal"]
        nama = request.POST["nama_pemilik"]
    
        cek = ModalAwal.objects.filter(
            tanggal=tanggal,
            nama_pemilik=nama
            ).exists()
        
        if cek:
            return redirect("/transaksi/modal-awal/")

        modal = ModalAwal.objects.create(

            tanggal=request.POST["tanggal"],

            ref=request.POST.get("ref"),

            nama_pemilik=request.POST["nama_pemilik"],

            jumlah_modal=int(
                request.POST["jumlah_modal"]
            ),

            keterangan=request.POST["keterangan"]
        )

        nominal = modal.jumlah_modal

        buat_jurnal(
            tanggal=modal.tanggal,
            ref=modal.ref,
            modal=modal,
            akun_obj=akun(101),
            debit=nominal
        )

        buat_jurnal(
            tanggal=modal.tanggal,
            ref=modal.ref,
            modal=modal,
            akun_obj=akun(301),
            kredit=nominal
        )

        return redirect(
            "/transaksi/modal-awal/"
        )

    return render(
        request,
        "transaksi/modal_awal.html",
        {
            "data_modal":
            ModalAwal.objects.all()
        }
    )

# ===========================
# EDIT MODAL AWAL
# ===========================

def edit_modal_awal(request, id):

    modal = get_object_or_404(
        ModalAwal,
        id=id
    )

    if request.method == "POST":

        modal.tanggal = request.POST["tanggal"]

        modal.ref = request.POST.get(
            "ref"
        )

        modal.nama_pemilik = request.POST[
            "nama_pemilik"
        ]

        modal.jumlah_modal = int(
            request.POST[
                "jumlah_modal"
            ]
        )

        modal.keterangan = request.POST[
            "keterangan"
        ]

        modal.save()

        jurnal = JurnalUmum.objects.filter(
            modal_awal=modal
        )

        if jurnal.count() >= 2:

            jurnal[0].tanggal = modal.tanggal
            jurnal[0].debit = modal.jumlah_modal
            jurnal[0].save()

            jurnal[1].tanggal = modal.tanggal
            jurnal[1].kredit = modal.jumlah_modal
            jurnal[1].save()

        return redirect(
            "/transaksi/modal-awal/"
        )

    return render(

        request,

        "transaksi/edit_modal_awal.html",

        {
            "modal": modal
        }
    )


# ===========================
# HAPUS MODAL AWAL
# ===========================

def hapus_modal_awal(
    request,
    id
):

    modal = get_object_or_404(
        ModalAwal,
        id=id
    )

    modal.delete()

    return redirect(
        "/transaksi/modal-awal/"
    )
    
# =================================
# PEMBELIAN
# =================================

def pembelian(request):

    if request.method == "POST":

        jumlah = int(
            request.POST["jumlah_barang"]
        )

        harga = int(
            request.POST["harga"]
        )

        total = jumlah * harga

        data = PembelianPersediaan.objects.create(

            tanggal=request.POST["tanggal"],

            nama_barang=request.POST["nama_barang"],

            jenis_barang=request.POST["jenis_barang"],

            satuan=request.POST["satuan"],

            jumlah_barang=jumlah,

            harga=harga,

            total_pembelian=total
        )
        
        # ==========================
        # UPDATE STOK
        # ==========================
        
        stok, created = StokBarang.objects.get_or_create(nama_barang=data.nama_barang, defaults={'satuan': data.satuan,'stok': 0,'harga_rata_rata': 0})
        
        stok_lama = stok.stok
        hpp_lama = stok.harga_rata_rata
        
        stok_baru = data.jumlah_barang
        harga_baru = data.harga
        
        total_lama = stok_lama * hpp_lama
        total_baru = stok_baru * harga_baru
        
        stok_total = stok_lama + stok_baru
        
        if stok_total > 0:
            stok.harga_rata_rata = ((total_lama + total_baru) // stok_total)
            stok.stok = stok_total
            stok.save()

        # ==========================
        # PILIH AKUN DEBIT
        # ==========================

        if data.jenis_barang == "PERSEDIAAN":

            akun_debit = akun(104)

        else:

            akun_debit = akun(105)

        # ==========================
        # JURNAL DEBIT
        # ==========================

        buat_jurnal(

            tanggal=data.tanggal,

            pembelian=data,

            akun_obj=akun_debit,

            debit=total

        )

        # ==========================
        # JURNAL KREDIT
        # ==========================

        buat_jurnal(

            tanggal=data.tanggal,

            pembelian=data,

            akun_obj=akun(101),

            kredit=total

        )

        return redirect(
            "/transaksi/pembelian/"
        )

    return render(

        request,

        "transaksi/pembelian.html",

        {
            "data_pembelian":
            PembelianPersediaan.objects.all()
        }
    )
    
    
def edit_pembelian(request, id):

    pembelian = get_object_or_404(
        PembelianPersediaan,
        id=id
    )

    if request.method == "POST":

        pembelian.tanggal = request.POST[
            "tanggal"
        ]

        pembelian.nama_barang = request.POST[
            "nama_barang"
        ]

        pembelian.jenis_barang = request.POST[
            "jenis_barang"
        ]

        pembelian.satuan = request.POST[
            "satuan"
        ]

        pembelian.jumlah_barang = int(
            request.POST[
                "jumlah_barang"
            ]
        )

        pembelian.harga = int(
            request.POST[
                "harga"
            ]
        )

        pembelian.total_pembelian = (

            pembelian.jumlah_barang
            *
            pembelian.harga

        )

        pembelian.save()
        
        # ==========================
        # UPDATE STOK
        # ==========================
        
        stok = StokBarang.objects.filter(
            nama_barang=pembelian.nama_barang).first()
        
        if stok:
            total_masuk = PembelianPersediaan.objects.filter(nama_barang=pembelian.nama_barang).aggregate(total=Sum('jumlah_barang'))['total'] or 0
            
            stok.stok = total_masuk
            stok.harga_rata_rata = pembelian.harga
            stok.save()

        # ==========================
        # HAPUS JURNAL LAMA
        # ==========================

        JurnalUmum.objects.filter(
            pembelian=pembelian
        ).delete()

        # ==========================
        # PILIH AKUN DEBIT
        # ==========================

        if pembelian.jenis_barang == "PERSEDIAAN":

            akun_debit = akun(104)

        else:

            akun_debit = akun(105)

        # ==========================
        # JURNAL DEBIT
        # ==========================

        buat_jurnal(

            tanggal=pembelian.tanggal,

            pembelian=pembelian,

            akun_obj=akun_debit,

            debit=pembelian.total_pembelian

        )

        # ==========================
        # JURNAL KREDIT
        # ==========================

        buat_jurnal(

            tanggal=pembelian.tanggal,

            pembelian=pembelian,

            akun_obj=akun(101),

            kredit=pembelian.total_pembelian

        )

        return redirect(
            "/transaksi/pembelian/"
        )

    context = {

        "pembelian": pembelian

    }

    return render(

        request,

        "transaksi/edit_pembelian.html",

        context
    )
    

def hapus_pembelian(request, id):

    data = get_object_or_404(
        PembelianPersediaan,
        id=id
    )

    JurnalUmum.objects.filter(
        pembelian=data
    ).delete()
    
    stok = StokBarang.objects.filter(nama_barang=data.nama_barang).first()
    
    if stok:
        stok.stok -= data.jumlah_barang
        
        if stok.stok < 0:
            stok.stok = 0
        
        stok.save()

    data.delete()

    return redirect(
        '/transaksi/pembelian/'
    )

# =================================
# PENJUALAN
# =================================

def penjualan(request):

    if request.method == "POST":

        petani = Petani.objects.get(
            id=request.POST["petani"]
        )
        
        barang = StokBarang.objects.get(
    id=request.POST["barang"]
)

        panen = int(
            request.POST["jumlah_panen"]
        )

        harga = int(
            request.POST["harga_jual"]
        )

        total = panen * harga
        
        # =========================
        # HPP PER SATUAN
        # =========================
        hpp_satuan = barang.harga_rata_rata
        hpp = panen * hpp_satuan

        # =================================
        # BAGI HASIL
        # =================================

        petani_share = (
            total * 70
        ) // 100

        pemerintah = (
            total * 30
        ) // 100

        # =================================
        # HPP
        # =================================

        hpp = panen * barang.harga_rata_rata    

        data = PenjualanJambu.objects.create(
            tanggal=request.POST["tanggal"],
            petani=petani,
            barang=barang,
            jumlah_panen=panen,
            harga_jual=harga,
            total_penjualan=total,
            bagian_petani=petani_share,
            bagian_pemerintah=pemerintah,
            hpp_satuan=hpp_satuan,
            total_hpp=hpp
        )

        # =================================
        # JURNAL PENJUALAN
        # =================================

        buat_jurnal(

            tanggal=data.tanggal,

            penjualan=data,

            akun_obj=akun(101),

            debit=total
        )

        buat_jurnal(

            tanggal=data.tanggal,

            penjualan=data,

            akun_obj=akun(401),

            kredit=total
        )

        # =================================
        # JURNAL HPP
        # =================================

        buat_jurnal(

            tanggal=data.tanggal,

            penjualan=data,

            akun_obj=akun(501),

            debit=hpp
        )

        buat_jurnal(

            tanggal=data.tanggal,

            penjualan=data,

            akun_obj=akun(104),

            kredit=hpp
        )

        # =================================
        # BAGIAN PETANI
        # =================================

        buat_jurnal(

            tanggal=data.tanggal,

            penjualan=data,

            akun_obj=akun(514),

            debit=petani_share
        )

        buat_jurnal(

            tanggal=data.tanggal,

            penjualan=data,

            akun_obj=akun(101),

            kredit=petani_share
        )

        # =================================
        # BAGIAN PEMERINTAH
        # =================================

        buat_jurnal(

            tanggal=data.tanggal,

            penjualan=data,

            akun_obj=akun(513),

            debit=pemerintah
        )

        buat_jurnal(

            tanggal=data.tanggal,

            penjualan=data,

            akun_obj=akun(205),

            kredit=pemerintah
        )

        return redirect(
            "/transaksi/penjualan/"
        )

    return render(

        request,

        "transaksi/penjualan.html",
        {
            "data_penjualan":PenjualanJambu.objects.all(),

            "data_petani":Petani.objects.all(),
            
            "data_barang": StokBarang.objects.filter(kategori='JAMBU')
        }
    )


def edit_penjualan(request, id):

    penjualan = get_object_or_404(
        PenjualanJambu,
        id=id
    )

    if request.method == 'POST':

        penjualan.tanggal = request.POST[
            'tanggal'
        ]

        penjualan.petani = (
            Petani.objects.get(
                id=request.POST[
                    'petani'
                ]
            )
        )

        penjualan.jumlah_panen = int(
            request.POST[
                'jumlah_panen'
            ]
        )

        penjualan.harga_jual = int(
            request.POST[
                'harga_jual'
            ]
        )

        penjualan.total_penjualan = (

            penjualan.jumlah_panen
            *
            penjualan.harga_jual

        )

        penjualan.bagian_petani = (

            penjualan.total_penjualan
            *
            70
            //
            100

        )

        penjualan.bagian_pemerintah = (

            penjualan.total_penjualan
            *
            30
            //
            100

        )

        penjualan.save()

        # =================================
        # HAPUS JURNAL LAMA
        # =================================

        JurnalUmum.objects.filter(
            penjualan=penjualan
        ).delete()

        # =================================
        # HPP
        # =================================

        hpp = (
            penjualan.total_penjualan
            // 2
        )

        # =================================
        # JURNAL PENJUALAN
        # =================================

        buat_jurnal(

            tanggal=penjualan.tanggal,

            ref=None,

            penjualan=penjualan,

            akun_obj=akun(101),

            debit=penjualan.total_penjualan

        )

        buat_jurnal(

            tanggal=penjualan.tanggal,

            ref=None,

            penjualan=penjualan,

            akun_obj=akun(401),

            kredit=penjualan.total_penjualan

        )

        # =================================
        # JURNAL HPP
        # =================================

        buat_jurnal(

            tanggal=penjualan.tanggal,

            ref=None,

            penjualan=penjualan,

            akun_obj=akun(501),

            debit=hpp

        )

        buat_jurnal(

            tanggal=penjualan.tanggal,

            ref=None,

            penjualan=penjualan,

            akun_obj=akun(104),

            kredit=hpp

        )

        # =================================
        # JURNAL BAGI HASIL PETANI
        # =================================

        buat_jurnal(

            tanggal=penjualan.tanggal,

            ref=None,

            penjualan=penjualan,

            akun_obj=akun(514),

            debit=penjualan.bagian_petani

        )

        buat_jurnal(

            tanggal=penjualan.tanggal,

            ref=None,

            penjualan=penjualan,

            akun_obj=akun(101),

            kredit=penjualan.bagian_petani

        )

        # =================================
        # JURNAL BAGI HASIL PEMERINTAH
        # =================================

        buat_jurnal(

            tanggal=penjualan.tanggal,

            ref=None,

            penjualan=penjualan,

            akun_obj=akun(513),

            debit=penjualan.bagian_pemerintah

        )

        buat_jurnal(

            tanggal=penjualan.tanggal,

            ref=None,

            penjualan=penjualan,

            akun_obj=akun(205),

            kredit=penjualan.bagian_pemerintah

        )

        return redirect(
            '/transaksi/penjualan/'
        )

    context = {

        'penjualan': penjualan,

        'data_petani':
        Petani.objects.all()

    }

    return render(

        request,

        'transaksi/edit_penjualan.html',

        context
    )
    
def hapus_penjualan(request, id):

    data = get_object_or_404(
        PenjualanJambu,
        id=id
    )

    JurnalUmum.objects.filter(
        penjualan=data
    ).delete()

    data.delete()

    return redirect(
        '/transaksi/penjualan/'
    )


# =================================
# JURNAL PENYESUAIAN
# =================================

def jurnal_penyesuaian(request):

    return redirect(
        '/transaksi/jurnal-umum/'
    )

# =================================
# JURNAL UMUM
# =================================

def jurnal_umum(request):

    jurnal = JurnalUmum.objects.select_related(
        'akun'
    ).all().order_by(
        'tanggal',
        'id'
    )

    total_debit = (
        jurnal.aggregate(
            Sum('debit')
        )['debit__sum']
        or 0
    )

    total_kredit = (
        jurnal.aggregate(
            Sum('kredit')
        )['kredit__sum']
        or 0
    )

    data = []

    tanggal_sekarang = None
    grup = []

    for item in jurnal:

        if tanggal_sekarang != item.tanggal:

            if grup:

                data.append(grup)

            grup = []

            tanggal_sekarang = item.tanggal

        grup.append(item)

    if grup:

        data.append(grup)

    context = {

        'group_jurnal': data,

        'total_debit': total_debit,

        'total_kredit': total_kredit

    }

    return render(

        request,

        'transaksi/jurnal_umum.html',

        context
    )

# =================================
# BUKU BESAR
# =================================

def buku_besar(request):

    data = defaultdict(list)

    saldo = defaultdict(int)

    jurnal = (
        JurnalUmum.objects
        .select_related("akun")
        .order_by("akun__kode", "tanggal", "id")
    )

    for j in jurnal:

        kode = f"{j.akun.kode} - {j.akun.nama}"

        # AKUN NORMAL DEBIT
        if j.akun.saldo_normal == "DEBIT":

            saldo[kode] += (
                (j.debit or 0)
                -
                (j.kredit or 0)
            )

        # AKUN NORMAL KREDIT
        else:

            saldo[kode] += (
                (j.kredit or 0)
                -
                (j.debit or 0)
            )

        data[kode].append({

            "tanggal": j.tanggal,

            "keterangan": j.keterangan,

            "debit": j.debit,

            "kredit": j.kredit,

            "saldo": saldo[kode]

        })

    return render(

        request,

        "transaksi/buku_besar.html",

        {

            "buku_besar_data":
            dict(data)

        }
    )
    
# =================================
# NERACA SALDO
# =================================    
def neraca_saldo(request):

    jurnal = (
        JurnalUmum.objects
        .select_related('akun')
        .all()
    )

    saldo = defaultdict(
        lambda: {
            'kode': '',
            'nama': '',
            'debit': 0,
            'kredit': 0
        }
    )

    for j in jurnal:

        kode = j.akun.kode

        saldo[kode]['kode'] = (
            j.akun.kode
        )

        saldo[kode]['nama'] = (
            j.akun.nama
        )

        saldo[kode]['debit'] += (
            j.debit or 0
        )

        saldo[kode]['kredit'] += (
            j.kredit or 0
        )

    data = []

    total_debit = 0
    total_kredit = 0

    for akun in saldo.values():

        selisih = (
            akun['debit']
            -
            akun['kredit']
        )

        if selisih >= 0:

            debit = selisih
            kredit = 0

        else:

            debit = 0
            kredit = abs(
                selisih
            )

        total_debit += debit
        total_kredit += kredit

        data.append({

            'kode':
            akun['kode'],

            'nama':
            akun['nama'],

            'debit':
            debit,

            'kredit':
            kredit
        })

    context = {

        'data': data,

        'total_debit':
        total_debit,

        'total_kredit':
        total_kredit
    }

    return render(

        request,

        'transaksi/neraca_saldo.html',

        context
    )

# =================================
# LABA RUGI
# =================================
def laba_rugi(request):

    # TOTAL PENDAPATAN
    pendapatan = (
        JurnalUmum.objects
        .filter(
            akun__kategori='PENDAPATAN'
        )
        .aggregate(
            total=Sum('kredit')
        )['total']
        or 0
    )

    # DETAIL BEBAN
    detail_beban = (
        JurnalUmum.objects
        .filter(
            akun__kategori='BEBAN',
            debit__gt=0
        )
        .select_related('akun')
    )

    # TOTAL BEBAN
    total_beban = (
        detail_beban.aggregate(
            total=Sum('debit')
        )['total']
        or 0
    )

    laba = (
        pendapatan -
        total_beban
    )

    context = {

        'pendapatan': pendapatan,

        'detail_beban': detail_beban,

        'total_beban': total_beban,

        'laba': laba
    }

    return render(
        request,
        'transaksi/laba_rugi.html',
        context
    )

def neraca(request):

    jurnal = JurnalUmum.objects.select_related('akun')

    aset = {}
    modal = {}

    for item in jurnal:

        kode = item.akun.kode

        kategori = item.akun.kategori.upper()

        if kategori == 'ASET':

            if kode not in aset:
                aset[kode] = {
                    'nama': item.akun.nama,
                    'saldo': 0
                }

            aset[kode]['saldo'] += (
                item.debit - item.kredit
            )

        elif kategori in ['PASIVA', 'MODAL']:

            if kode not in modal:
                modal[kode] = {
                    'nama': item.akun.nama,
                    'saldo': 0
                }

            modal[kode]['saldo'] += (
                item.kredit - item.debit
            )

    total_aset = sum(
        x['saldo']
        for x in aset.values()
    )

    total_modal = sum(
        x['saldo']
        for x in modal.values()
    )

    return render(
        request,
        'transaksi/neraca.html',
        {
            'aset': aset,
            'modal': modal,
            'total_aset': total_aset,
            'total_modal': total_modal
        }
    )

def arus_kas(request):

    jurnal = (
        JurnalUmum.objects
        .filter(
            akun__kode='101'
        )
        .order_by(
            'tanggal',
            'id'
        )
    )

    kas_masuk = 0
    kas_keluar = 0

    detail = []

    saldo = 0

    for x in jurnal:

        masuk = x.debit or 0
        keluar = x.kredit or 0

        saldo += (
            masuk -
            keluar
        )

        kas_masuk += masuk
        kas_keluar += keluar

        detail.append({

            'tanggal':
            x.tanggal,

            'keterangan':
            x.keterangan,

            'masuk':
            masuk,

            'keluar':
            keluar,

            'saldo':
            saldo
        })

    context = {

        'detail': detail,

        'kas_masuk': kas_masuk,

        'kas_keluar': kas_keluar,

        'saldo_akhir': saldo

    }

    return render(

        request,

        'transaksi/arus_kas.html',

        context
    )
    
# =================================
# STOK BARANG
# =================================
def stok_barang(request):

    data = StokBarang.objects.all()

    return render(

        request,

        'transaksi/stok_barang.html',

        {
            'data': data
        }
    )

# =================================
# JURNAL PENUTUP
# =================================

def jurnal_penutup(request):

    total_penjualan = (
        JurnalUmum.objects.filter(
            akun__kode='401'
        ).aggregate(
            total=Sum('kredit')
        )['total']
        or 0
    )

    total_hpp = (
        JurnalUmum.objects.filter(
            akun__kode='501'
        ).aggregate(
            total=Sum('debit')
        )['total']
        or 0
    )

    total_beban_petani = (
        JurnalUmum.objects.filter(
            akun__kode='514'
        ).aggregate(
            total=Sum('debit')
        )['total']
        or 0
    )

    total_beban_retribusi = (
        JurnalUmum.objects.filter(
            akun__kode='513'
        ).aggregate(
            total=Sum('debit')
        )['total']
        or 0
    )

    total_beban_perlengkapan = (
        JurnalUmum.objects.filter(
            akun__kode='507'
        ).aggregate(
            total=Sum('debit')
        )['total']
        or 0
    )

    total_beban = (
        total_hpp +
        total_beban_petani +
        total_beban_retribusi +
        total_beban_perlengkapan
    )

    laba = (
        total_penjualan -
        total_beban
    )

    if request.method == "POST":

        tanggal = request.POST["tanggal"]

        sudah_ada = JurnalUmum.objects.filter(
            tanggal=tanggal,
            akun__kode='302'
        ).exists()

        if sudah_ada:

            tanggal_penutupan = (
                JurnalUmum.objects.filter(
                    akun__kode='302'
                ).values(
                    'tanggal'
                ).distinct()
            )

            return render(
                request,
                "transaksi/jurnal_penutup.html",
                {
                    "penjualan": total_penjualan,
                    "hpp": total_hpp,
                    "beban_petani": total_beban_petani,
                    "beban_pemerintah": total_beban_retribusi,
                    "beban_perlengkapan": total_beban_perlengkapan,
                    "laba": laba,
                    "tanggal_penutupan": tanggal_penutupan,
                    "error": "Jurnal penutup tanggal tersebut sudah ada."
                }
            )

        # =====================
        # TUTUP PENJUALAN
        # =====================

        if total_penjualan > 0:

            buat_jurnal(
                tanggal=tanggal,
                akun_obj=akun(401),
                debit=total_penjualan
            )

            buat_jurnal(
                tanggal=tanggal,
                akun_obj=akun(302),
                kredit=total_penjualan
            )

        # =====================
        # TUTUP HPP
        # =====================

        if total_hpp > 0:

            buat_jurnal(
                tanggal=tanggal,
                akun_obj=akun(302),
                debit=total_hpp
            )

            buat_jurnal(
                tanggal=tanggal,
                akun_obj=akun(501),
                kredit=total_hpp
            )

        # =====================
        # TUTUP BEBAN PETANI
        # =====================

        if total_beban_petani > 0:

            buat_jurnal(
                tanggal=tanggal,
                akun_obj=akun(302),
                debit=total_beban_petani
            )

            buat_jurnal(
                tanggal=tanggal,
                akun_obj=akun(514),
                kredit=total_beban_petani
            )

        # =====================
        # TUTUP BEBAN PEMERINTAH
        # =====================

        if total_beban_retribusi > 0:

            buat_jurnal(
                tanggal=tanggal,
                akun_obj=akun(302),
                debit=total_beban_retribusi
            )

            buat_jurnal(
                tanggal=tanggal,
                akun_obj=akun(513),
                kredit=total_beban_retribusi
            )

        # =====================
        # TUTUP BEBAN PERLENGKAPAN
        # =====================

        if total_beban_perlengkapan > 0:

            buat_jurnal(
                tanggal=tanggal,
                akun_obj=akun(302),
                debit=total_beban_perlengkapan
            )

            buat_jurnal(
                tanggal=tanggal,
                akun_obj=akun(507),
                kredit=total_beban_perlengkapan
            )

        # =====================
        # TUTUP LABA / RUGI
        # =====================

        if laba > 0:

            buat_jurnal(
                tanggal=tanggal,
                akun_obj=akun(302),
                debit=laba
            )

            buat_jurnal(
                tanggal=tanggal,
                akun_obj=akun(301),
                kredit=laba
            )

        elif laba < 0:

            rugi = abs(laba)

            buat_jurnal(
                tanggal=tanggal,
                akun_obj=akun(301),
                debit=rugi
            )

            buat_jurnal(
                tanggal=tanggal,
                akun_obj=akun(302),
                kredit=rugi
            )

        return redirect(
            "/transaksi/jurnal-umum/"
        )

    tanggal_penutupan = (
        JurnalUmum.objects.filter(
            akun__kode='302'
        ).values(
            'tanggal'
        ).distinct()
    )

    return render(
        request,
        "transaksi/jurnal_penutup.html",
        {
            "penjualan": total_penjualan,
            "hpp": total_hpp,
            "beban_petani": total_beban_petani,
            "beban_pemerintah": total_beban_retribusi,
            "beban_perlengkapan": total_beban_perlengkapan,
            "total_beban": total_beban,
            "laba": laba,
            "tanggal_penutupan": tanggal_penutupan,
        }
    )

def hapus_jurnal_penutup(request, tanggal):

    akun_penutup = [
        '301',
        '302',
        '401',
        '501',
        '507',
        '513',
        '514',
    ]

    JurnalUmum.objects.filter(
        tanggal=tanggal,
        akun__kode__in=akun_penutup
    ).delete()

    return redirect(
        "/transaksi/jurnal-penutup/"
    )
    
# =================================
# NERACA SETELAH PENUTUPAN
# =================================

def neraca_setelah_penutupan(request):

    jurnal = JurnalUmum.objects.select_related(
        'akun'
    )

    data = []

    total_debit = 0
    total_kredit = 0

    akun_list = COA.objects.exclude(
        kategori__in=[
            'PENDAPATAN',
            'BEBAN'
        ]
    )

    for akun in akun_list:

        debit = (
            jurnal.filter(
                akun=akun
            ).aggregate(
                total=Sum('debit')
            )['total']
            or 0
        )

        kredit = (
            jurnal.filter(
                akun=akun
            ).aggregate(
                total=Sum('kredit')
            )['total']
            or 0
        )

        # ======================
        # HITUNG SALDO AKHIR
        # ======================

        if akun.saldo_normal == 'DEBIT':

            saldo = debit - kredit

            if saldo >= 0:
                debit_akhir = saldo
                kredit_akhir = 0
            else:
                debit_akhir = 0
                kredit_akhir = abs(saldo)

        else:

            saldo = kredit - debit

            if saldo >= 0:
                debit_akhir = 0
                kredit_akhir = saldo
            else:
                debit_akhir = abs(saldo)
                kredit_akhir = 0

        # lewati akun saldo nol

        if debit_akhir == 0 and kredit_akhir == 0:
            continue

        data.append({

            'kode': akun.kode,
            'nama': akun.nama,
            'debit': debit_akhir,
            'kredit': kredit_akhir

        })

        total_debit += debit_akhir
        total_kredit += kredit_akhir

    context = {

        'data': data,

        'total_debit': total_debit,

        'total_kredit': total_kredit

    }

    return render(

        request,

        'transaksi/neraca_setelah_penutupan.html',

        context
    )
    
# =================================
# JURNAL PENYESUAIAN
# =================================
def jurnal_penyesuaian(request):

    total_perlengkapan = (

        PembelianPersediaan.objects.filter(
            jenis_barang='PERLENGKAPAN'
        ).aggregate(
            total=Sum('total_pembelian')
        )['total']

        or 0
    )

    if request.method == "POST":

        tanggal = request.POST["tanggal"]

        perlengkapan_tersisa = int(
            request.POST["perlengkapan_tersisa"]
        )

        beban_perlengkapan = (
            total_perlengkapan -
            perlengkapan_tersisa
        )

        if beban_perlengkapan < 0:
            messages.error(
                request,
                "Perlengkapan tersisa tidak boleh lebih besar dari total perlengkapan."
            )

            return redirect(
                '/transaksi/jurnal-penyesuaian/'
            )

        JurnalPenyesuaian.objects.create(

            tanggal=tanggal,

            perlengkapan_tersisa=perlengkapan_tersisa,

            total_perlengkapan=total_perlengkapan,

            beban_perlengkapan=beban_perlengkapan,
            akun_debit='507 - Beban Perlengkapan',
             akun_kredit='105 - Perlengkapan'
        )

        return redirect(
            '/transaksi/jurnal-penyesuaian/'
        )

    histori = JurnalPenyesuaian.objects.order_by(
        '-tanggal'
    )

    return render(

        request,

        'transaksi/jurnal_penyesuaian.html',

        {
            'total_perlengkapan': total_perlengkapan,
            'histori': histori
        }
    )
    
def hapus_jurnal_penyesuaian(request, pk):

    data = get_object_or_404(
        JurnalPenyesuaian,
        pk=pk
    )

    tanggal = data.tanggal

    beban = data.beban_perlengkapan

    JurnalUmum.objects.filter(
        tanggal=tanggal,
        akun__kode='507',
        debit=beban
    ).delete()

    JurnalUmum.objects.filter(
        tanggal=tanggal,
        akun__kode='105',
        kredit=beban
    ).delete()

    data.delete()

    return redirect(
        '/transaksi/jurnal-penyesuaian/'
    )

# =================================
# NERACA LAJUR
# =================================
def neraca_lajur(request):

    akun_list = COA.objects.all()
    data = []

    for akun in akun_list:

        # =========================
        # NERACA SALDO (JURNAL UMUM SAJA)
        # =========================
        total_debit = JurnalUmum.objects.filter(
            akun=akun
            ).aggregate(
                total=Sum('debit')
                )['total'] or 0
            
        total_kredit = JurnalUmum.objects.filter(
            akun=akun
            ).aggregate(
                total=Sum('kredit')
                )['total'] or 0
            
        saldo = total_debit - total_kredit
        
        if saldo >= 0:
            ns_debit = saldo
            ns_kredit = 0
            
        else:
            ns_debit = 0
            ns_kredit = abs(saldo)

        # =========================
        # PENYESUAIAN 
        # =========================
        adj_debit = 0
        adj_kredit = 0
        
        # Beban Perlengkapan (507)
        if akun.kode == '507':
            adj_debit = (JurnalPenyesuaian.objects.aggregate(total=Sum('beban_perlengkapan'))['total']or 0)
        
        # Perlengkapan (105)
        elif akun.kode == '105':
            adj_kredit = (
                JurnalPenyesuaian.objects.aggregate(total=Sum('beban_perlengkapan'))['total']or 0)

        # =========================
        # SETELAH PENYESUAIAN
        # =========================
        saldo = ((ns_debit + adj_debit)-(ns_kredit + adj_kredit))
        if saldo>= 0:
            after_debit = saldo
            after_kredit = 0
        else:
            after_debit = 0
            after_kredit = abs(saldo)

        # =========================
        # LABA RUGI (SIMPLE RULE)
        # =========================
        lr_debit = 0
        lr_kredit = 0
        
        if akun.kode in ["501", "507", "513", "514"]:
            lr_debit = after_debit
            
        elif akun.kode == "401":
            lr_kredit = after_kredit

        # =========================
        # NERACA
        # =========================
        neraca_debit = 0
        neraca_kredit = 0
        
        if akun.kode in ["101", "104", "105"]:
            neraca_debit = after_debit
        elif akun.kode in ["205", "301"]:
            neraca_kredit = after_kredit

        data.append({
            'akun': akun.nama,
            'ns_debit': ns_debit,
            'ns_kredit': ns_kredit,
            'adj_debit': adj_debit,
            'adj_kredit': adj_kredit,
            'after_debit': after_debit,
            'after_kredit': after_kredit,
            'lr_debit': lr_debit,
            'lr_kredit': lr_kredit,
            'neraca_debit': neraca_debit,
            'neraca_kredit': neraca_kredit,
        })

    return render(request, 'transaksi/neraca_lajur.html', {'data': data})


def perubahan_modal(request):

    # =========================
    # HITUNG LABA / RUGI DARI SUMBER YANG SAMA DENGAN LABA RUGI
    # =========================

    pendapatan = (
        JurnalUmum.objects
        .filter(akun__kategori='PENDAPATAN')
        .aggregate(total=Sum('kredit'))['total']
        or 0
    )

    beban = (
        JurnalUmum.objects
        .filter(akun__kategori='BEBAN')
        .aggregate(total=Sum('debit'))['total']
        or 0
    )

    laba_rugi = pendapatan - beban

    # =========================
    # MODAL AWAL (HARUS SESUAI DATA KAMU)
    # =========================
    modal_awal = 5000000

    # =========================
    # RUGI BERSIH
    # =========================
    if laba_rugi < 0:
        rugi_bersih = abs(laba_rugi)
    else:
        rugi_bersih = 0

    # =========================
    # PRIVE (BELUM ADA DATA → 0)
    # =========================
    prive = 0

    # =========================
    # MODAL AKHIR
    # =========================
    modal_akhir = modal_awal - rugi_bersih - prive

    return render(request, 'transaksi/perubahan_modal.html', {
        'modal_awal': modal_awal,
        'rugi_bersih': rugi_bersih,
        'prive': prive,
        'modal_akhir': modal_akhir,
    })
    

def jurnal_pembalik(request):

    data = []

    penyesuaian = JurnalPenyesuaian.objects.all()

    for j in penyesuaian:

        # ==================================================
        # LOGIKA PEMBALIK (BASED ON CASE KAMU SEKARANG)
        # ==================================================

        # contoh: perlengkapan
        if hasattr(j, 'beban_perlengkapan'):

            debit = j.perlengkapan_tersisa
            kredit = j.beban_perlengkapan

            data.append({
                'tanggal': '01/05/2026',
                'akun_debit': 'Perlengkapan',
                'akun_kredit': 'Beban Perlengkapan',
                'debit': debit,
                'kredit': kredit
            })

    return render(request, 'transaksi/jurnal_pembalik.html', {'data': data})

def neraca_saldo_setelah_penyesuaian(request):

    akun_list = COA.objects.all()

    data = []

    total_debit = 0
    total_kredit = 0

    # =========================
    # TOTAL PENYESUAIAN
    # =========================

    total_beban_perlengkapan = (

        JurnalPenyesuaian.objects.aggregate(
            total=Sum('beban_perlengkapan')
        )['total']

        or 0
    )

    for akun in akun_list:

        # =========================
        # SALDO AWAL
        # =========================

        debit = JurnalUmum.objects.filter(
            akun=akun
        ).aggregate(
            total=Sum('debit')
        )['total'] or 0

        kredit = JurnalUmum.objects.filter(
            akun=akun
        ).aggregate(
            total=Sum('kredit')
        )['total'] or 0

        saldo = debit - kredit

        # =========================
        # PENYESUAIAN
        # =========================

        if akun.kode == '105':

            saldo -= total_beban_perlengkapan

        elif akun.kode == '507':

            saldo += total_beban_perlengkapan

        # =========================
        # TAMPILKAN DEBIT/KREDIT
        # =========================

        if saldo >= 0:

            debit_akhir = saldo
            kredit_akhir = 0

        else:

            debit_akhir = 0
            kredit_akhir = abs(saldo)

        total_debit += debit_akhir
        total_kredit += kredit_akhir

        data.append({

            'kode': akun.kode,

            'nama': akun.nama,

            'debit': debit_akhir,

            'kredit': kredit_akhir

        })

    return render(

        request,

        'transaksi/neraca_saldo_setelah_penyesuaian.html',

        {

            'data': data,

            'total_debit': total_debit,

            'total_kredit': total_kredit

        }
    )