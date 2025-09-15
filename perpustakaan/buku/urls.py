from django.urls import path
from . import views

app_name = 'buku'

urlpatterns = [
    path('', views.daftar_buku, name='daftar'),
    path('create/', views.tambah_buku, name='tambah'),
    path('edit/<int:id>/', views.edit_buku, name='edit'),
    path('hapus/<int:id>/', views.hapus_buku, name='hapus'),
    path('detail/<int:id>/', views.detail_buku, name='detail'),
    path('peminjaman/tambah/<int:id>/', views.tambah_peminjaman, name='tambah_peminjaman'),
    path('peminjaman/daftar', views.lihat_peminjaman, name='daftar_peminjaman'),
    path('peminjaman/aksi/<int:id>/', views.aksi_peminjaman, name='aksi_peminjaman'),
]