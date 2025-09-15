from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Q, Case, When, Value, IntegerField
from django.contrib import messages
from datetime import date
from .models import Buku, Peminjaman
from .forms import BukuForm
from utils.checks import is_operator, is_users, get_role, login_required, operator_required, users_required

# Menambahkan buku baru
@operator_required
def tambah_buku(request):
    if request.method == 'POST':
        form = BukuForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Berhasil menambahkan buku baru.')
            return redirect('buku:daftar')
    else:
        form = BukuForm()
    return render(request, 'buku/tambah_buku.html', {'form': form})

# Melihat semua daftar buku
def daftar_buku(request):
    role = get_role(request.user)
    buku = Buku.objects.all()

    # Memfilter buku berdasarkan input query
    query = request.GET.get('q')
    if query:
        buku = buku.filter(
            Q(judul__icontains=query) | Q(penulis__icontains=query)
        ).distinct()


    context = {
        'buku': buku,
        'role': role,
    }

    return render(request, 'buku/daftar_buku.html', context)

# Mengedit buku berdasarkan id
@operator_required
def edit_buku(request, id):
    buku = get_object_or_404(Buku, id=id)
    if request.method == 'POST':
        form = BukuForm(request.POST, request.FILES, instance=buku)
        if form.is_valid():
            form.save()
            messages.success(request, f'Berhasil mengedit buku dengan judul "{buku.judul}".')
            return redirect('buku:daftar')
    else:
        form = BukuForm(instance=buku)

    return render(request, 'buku/edit_buku.html', {'form': form})

# Menghapus buku berdasarkan id
@operator_required
def hapus_buku(request, id):
    buku = get_object_or_404(Buku, id=id)
    buku.delete()

    messages.error(request, f'Berhasil menghapus buku dengan judul "{buku.judul}".')
    return redirect('buku:daftar')

# Menampilkan detail Buku
@login_required
def detail_buku(request, id):
    role = get_role(request.user)
    buku = get_object_or_404(Buku, id=id)

    context = {
        'buku': buku,
        'role': role,
    }

    return render(request, 'buku/detail_buku.html', context)

# Tambah Peminjaman
@users_required
def tambah_peminjaman(request, id):
    user = request.user
    buku = get_object_or_404(Buku, id=id)

    # Menolak peminjaman jika stok habis
    if buku.stok > 0:
        Peminjaman.objects.create(user=user, buku=buku, status='dipinjam')
        buku.stok -= 1
        buku.save()

        messages.success(request, f'Anda berhasil meminjam buku "{buku.judul}".')
        return redirect('buku:daftar')
    
    else:
        messages.error(request, f'Stok buku "{buku.judul}" tidak tersedia untuk dipinjam.')
        return redirect('buku:daftar')

# Menampilkan data Peminjaman
@login_required
def lihat_peminjaman(request):
    user = request.user
    query = request.GET.get('q')
    status_filter = request.GET.get('status')

    status_order = [
        'dipinjam',
        'dikembalikan',
        'tidak tersedia'
    ]

    # Mengubah status menjadi angka untuk keperluan pengurutan
    ordering_field = Case(
        *[When(status=s, then=Value(i)) for i, s in enumerate(status_order)],
        default=Value(len(status_order)),
        output_field=IntegerField()
    )

    # Pemisahan logika user dan operator untuk menampilkan hasil yang berbeda
    if is_operator(user):
        peminjaman = Peminjaman.objects.all()
        peminjaman = peminjaman.order_by('-tanggal_pinjam')
    else:
        peminjaman = Peminjaman.objects.filter(user=user)
        peminjaman = peminjaman.order_by(ordering_field, '-tanggal_pinjam')

    # Memfilter buku berdasarkan query input
    if query:
        peminjaman = peminjaman.filter(
            Q(buku__judul__icontains=query) | Q(buku__penulis__icontains=query) | Q(user__username__icontains=query)
        ).distinct()
    
    # Memfilter buku berdasarkan Status
    if status_filter:
        peminjaman = peminjaman.filter(status=status_filter)

    context = {
        'peminjaman': peminjaman,
        'role' : get_role(request.user),
    }

    return render(request, 'peminjaman/daftar_peminjaman.html', context)

# Aksi Peminjaman mengembalikan untuk user atau membatalkan untuk operator
@login_required
def aksi_peminjaman(request, id):
    user = request.user
    peminjaman = get_object_or_404(Peminjaman, id=id)

    # Logika untuk user
    if is_users(user):
        if peminjaman.status == 'dipinjam':
            peminjaman.status = 'dikembalikan'
            peminjaman.buku.stok += 1
            peminjaman.buku.save()
            peminjaman.tanggal_kembali = date.today()
            peminjaman.save()
            messages.success(request, f'Anda berhasil mengembalikan buku "{peminjaman.buku.judul}".')
        else:
            messages.error(request, f'Buku "{peminjaman.buku.judul}" sudah dikembalikan sebelumnya.')
    
    # Logika untuk operator
    elif is_operator(user):
        if peminjaman.status == 'dipinjam':
            peminjaman.status = 'tidak_tersedia'
            peminjaman.save()
            messages.success(request, f'Anda telah membatalkan peminjaman buku "{peminjaman.buku.judul}".')
        else:
            messages.error(request, f'Peminjaman buku "{peminjaman.buku.judul}" tidak dapat dibatalkan karena sudah dikembalikan.')

    return redirect('buku:daftar_peminjaman')