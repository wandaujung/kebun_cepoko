from masterdata.models import TemplateJurnal
from .models import JurnalUmum


def generate_jurnal(
    transaksi,
    tanggal,
    nominal,
    sumber=None,
    keterangan=""
):

    template = (
        TemplateJurnal.objects
        .filter(
            transaksi=transaksi
        )
        .order_by(
            'urutan'
        )
    )

    for row in template:

        debit = 0
        kredit = 0

        if row.posisi == "DEBIT":
            debit = nominal
        else:
            kredit = nominal

        JurnalUmum.objects.create(

            modal_awal=sumber,

            tanggal=tanggal,

            akun=row.akun,

            keterangan=row.akun.nama,

            ref=row.akun.kode,

            debit=debit,

            kredit=kredit
        )