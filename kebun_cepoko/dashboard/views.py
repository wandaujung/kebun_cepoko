from django.shortcuts import render
from django.db.models import Sum
from transaksi.models import JurnalUmum
from django.contrib.auth.decorators import login_required

@login_required
def dashboard(request):
        
    jurnal = JurnalUmum.objects.select_related('akun')

    # =====================================
    # KAS (Akun 101)
    # =====================================

    kas_debit = (
        jurnal.filter(
            akun__kode='101'
        ).aggregate(
            total=Sum('debit')
        )['total']
        or 0
    )

    kas_kredit = (
        jurnal.filter(
            akun__kode='101'
        ).aggregate(
            total=Sum('kredit')
        )['total']
        or 0
    )

    kas = kas_debit - kas_kredit

    # =====================================
    # PENDAPATAN
    # =====================================

    pendapatan = (
        jurnal.filter(
            akun__kategori='PENDAPATAN'
        ).aggregate(
            total=Sum('kredit')
        )['total']
        or 0
    )

    # =====================================
    # TOTAL BEBAN
    # =====================================

    total_beban = 0

    akun_beban = [
        '501',
        '507',
        '513',
        '514',
        '515'
    ]

    for kode in akun_beban:

        total_beban += (
            jurnal.filter(
                akun__kode=kode
            ).aggregate(
                total=Sum('debit')
            )['total']
            or 0
        )

    # =====================================
    # LABA RUGI
    # =====================================

    laba_rugi = pendapatan - total_beban

    # =====================================
    # TOTAL ASET
    # =====================================

    aset = 0

    for kode in ['101', '104', '105']:

        debit = (
            jurnal.filter(
                akun__kode=kode
            ).aggregate(
                total=Sum('debit')
            )['total']
            or 0
        )

        kredit = (
            jurnal.filter(
                akun__kode=kode
            ).aggregate(
                total=Sum('kredit')
            )['total']
            or 0
        )

        aset += (debit - kredit)

    # =====================================
    # TOTAL UTANG
    # =====================================

    utang = (
        jurnal.filter(
            akun__kode='205'
        ).aggregate(
            total=Sum('kredit')
        )['total']
        or 0
    )

    # =====================================
    # TRANSAKSI TERBARU
    # =====================================

    transaksi = (
        JurnalUmum.objects
        .select_related('akun')
        .order_by('-tanggal', '-id')[:10]
    )

    context = {

        'kas': kas,

        'pendapatan': pendapatan,

        'beban': total_beban,

        'laba_rugi': laba_rugi,

        'aset': aset,

        'utang': utang,

        'transaksi': transaksi,
    }

    return render(
        request,
        'dashboard.html',
        context
    )