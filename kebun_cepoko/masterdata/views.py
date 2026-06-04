from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Petani
from .models import COA

@login_required(login_url='/login/')
# MENAMPILKAN DATA PETANI
def petani_list(request):
    data_petani = Petani.objects.all()

    context = {
        'data_petani': data_petani
    }

    return render(request, 'masterdata/petani_list.html', context)


def tambah_petani(request):

    if request.method == 'POST':

        Petani.objects.create(

            nama=request.POST['nama'],

            alamat=request.POST.get(
                'alamat'
            ),

            telepon=request.POST.get(
                'telepon'
            )

        )

        return redirect('petani_list')

    return render(
        request,
        'masterdata/petani_form.html'
    )


# EDIT PETANI
def edit_petani(request, id):

    petani = get_object_or_404(
        Petani,
        id=id
    )

    if request.method == 'POST':

        petani.nama = request.POST['nama']

        petani.alamat = request.POST.get(
            'alamat'
        )

        petani.telepon = request.POST.get(
            'telepon'
        )

        petani.save()

        return redirect(
            'petani_list'
        )

    return render(

        request,

        'masterdata/petani_form.html',

        {
            'petani': petani
        }
    )
    
    
# HAPUS PETANI
def hapus_petani(request, id):

    petani = get_object_or_404(
        Petani,
        id=id
    )

    petani.delete()

    return redirect('/petani/')

def data_coa(request):
    data = COA.objects.all()
    return render(request, 'masterdata/coa.html',{'data': data})