from django.db import models

# Create your models here.
class Petani(models.Model):

    nama = models.CharField(
        max_length=100
    )

    alamat = models.TextField(
        blank=True,
        null=True
    )

    telepon = models.CharField(
        max_length=20,
        blank=True,
        null=True
    )

    def __str__(self):
        return self.nama

class COA(models.Model):

    SALDO_CHOICES = [
        ('DEBIT','DEBIT'),
        ('KREDIT','KREDIT'),
    ]

    KATEGORI_CHOICES = [
        ('ASET','ASET'),
        ('LIABILITAS', 'Liabilitas'),
        ('EKUITAS', 'Ekuitas'),
        ('PASIVA','PASIVA'),
        ('PENDAPATAN','PENDAPATAN'),
        ('BEBAN','BEBAN'),
    ]
    

    kode = models.CharField(max_length=10)

    nama = models.CharField(max_length=100)

    kategori = models.CharField(
        max_length=20,
        choices=KATEGORI_CHOICES
    )

    saldo_normal = models.CharField(
        max_length=10,
        choices=SALDO_CHOICES
    )

    class Meta:

        ordering = ["kode"]

    def __str__(self):

        return f"{self.kode} - {self.nama}"
    
class TemplateJurnal(models.Model):

    transaksi = models.CharField(
        max_length=100
    )

    akun = models.ForeignKey(
        COA,
        on_delete=models.CASCADE
    )

    posisi = models.CharField(
        max_length=10,
        choices=[
            ("DEBIT","DEBIT"),
            ("KREDIT","KREDIT")
        ]
    )

    urutan = models.IntegerField(
        default=1
    )

    def __str__(self):

        return f"{self.transaksi} - {self.akun.nama}"