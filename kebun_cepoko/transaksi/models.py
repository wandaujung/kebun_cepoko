from django.db import models
from masterdata.models import Petani, COA


from django.db import models


class ModalAwal(models.Model):

    tanggal = models.DateField()

    ref = models.CharField(
        max_length=20,
        blank=True,
        null=True
    )

    nama_pemilik = models.CharField(
        max_length=100
    )

    jumlah_modal = models.BigIntegerField()

    keterangan = models.TextField(
        blank=True,
        null=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )
    def __str__(self):
        return f"{self.nama_pemilik} - {self.jumlah_modal}"


class PembelianPersediaan(models.Model):

    tanggal = models.DateField()

    nama_barang = models.CharField(
        max_length=100
    )

    jenis_barang = models.CharField(
        max_length=20,
        choices=[
            ('PERSEDIAAN', 'Persediaan'),
            ('PERLENGKAPAN', 'Perlengkapan')
        ]
    )

    satuan = models.CharField(
        max_length=20
    )

    jumlah_barang = models.IntegerField()

    harga = models.BigIntegerField()

    total_pembelian = models.BigIntegerField()

class StokBarang(models.Model):

    KATEGORI = (
        ('JAMBU', 'Jambu'),
        ('OPERASIONAL', 'Operasional'),
    )

    nama_barang = models.CharField(
        max_length=100
    )

    kategori = models.CharField(
        max_length=20,
        choices=KATEGORI,
        default='OPERASIONAL'
    )

    satuan = models.CharField(
        max_length=20
    )

    stok = models.IntegerField(
        default=0
    )

    harga_rata_rata = models.BigIntegerField(
        default=0
    )

    def __str__(self):
        return self.nama_barang
    
class PenjualanJambu(models.Model):

    tanggal = models.DateField()

    petani = models.ForeignKey(
        Petani,
        on_delete=models.CASCADE
    )

    barang = models.ForeignKey(
        StokBarang,
        on_delete=models.CASCADE
    )

    jumlah_panen = models.IntegerField()

    harga_jual = models.BigIntegerField()

    total_penjualan = models.BigIntegerField()

    bagian_petani = models.BigIntegerField()

    bagian_pemerintah = models.BigIntegerField()

    hpp_satuan = models.BigIntegerField(
        default=0
    )

    total_hpp = models.BigIntegerField(
        default=0
    )

    def __str__(self):
        return f"{self.tanggal} - {self.barang.nama_barang}"

class JurnalUmum(models.Model):

    modal_awal = models.ForeignKey(
        ModalAwal,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )

    pembelian = models.ForeignKey(
        PembelianPersediaan,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )

    penjualan = models.ForeignKey(
        PenjualanJambu,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )

    tanggal = models.DateField()

    keterangan = models.CharField(
        max_length=255
    )

    ref = models.CharField(
        max_length=20,
        blank=True,
        null=True
    )

    akun = models.ForeignKey(
        COA,
        on_delete=models.CASCADE
    )

    debit = models.BigIntegerField(
        default=0
    )

    kredit = models.BigIntegerField(
        default=0
    )

    dibuat = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        ordering = [
            'tanggal',
            'id'
        ]

    def __str__(self):

        return (
            f"{self.tanggal}"
            f" - "
            f"{self.akun.nama}"
        )

class JurnalPenyesuaian(models.Model):

    tanggal = models.DateField()

    total_perlengkapan = models.BigIntegerField()

    perlengkapan_tersisa = models.BigIntegerField()

    beban_perlengkapan = models.BigIntegerField()

    akun_debit = models.CharField(
        max_length=100,
        default='507 - Beban Perlengkapan'
    )

    akun_kredit = models.CharField(
        max_length=100,
        default='105 - Perlengkapan'
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f"JP-{self.tanggal}"