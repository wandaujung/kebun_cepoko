from django.contrib import admin

from .models import (
    ModalAwal,
    PembelianPersediaan,
    PenjualanJambu,
    JurnalUmum,
    StokBarang
)


admin.site.register(ModalAwal)

admin.site.register(PembelianPersediaan)

admin.site.register(PenjualanJambu)

admin.site.register(JurnalUmum)

admin.site.register(StokBarang)