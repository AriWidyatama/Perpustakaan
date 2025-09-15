from django.db import models
from django.contrib.auth.models import User

class Buku(models.Model):
    judul = models.CharField(max_length=200)
    penulis = models.CharField(max_length=100)
    tahun_terbit = models.IntegerField()
    stok = models.IntegerField(default=0)
    gambar = models.ImageField(upload_to="buku/", blank=True, null=True)

    def __str__(self):
        return self.judul
    
class Peminjaman(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    buku = models.ForeignKey(Buku, on_delete=models.CASCADE)
    status = models.CharField(max_length=20, choices=[('dipinjam', 'Dipinjam'), ('dikembalikan', 'Dikembalikan'), 
                                                      ('tidak_tersedia', 'Tidak Tersedia')], default='dipinjam')
    tanggal_pinjam = models.DateField(auto_now_add=True)
    tanggal_kembali = models.DateField(null=True, blank=True)
