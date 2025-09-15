from django import forms
from .models import Buku
from PIL import Image
from io import BytesIO
from django.core.files.base import ContentFile

# Form Tambah dan Edit data Buku
class BukuForm(forms.ModelForm):
    class Meta:
        model = Buku
        fields = ['judul', 'penulis', 'tahun_terbit', 'stok', 'gambar']

    # Validasi dan pembersihan gambar untuk menghindari script dalam gambar
    def clean_gambar(self):
        gambar = self.cleaned_data.get("gambar")

        if not gambar:
            return gambar

        # Melangkahi proses untuk edit jika gambar tidak di upload ulang
        if hasattr(gambar, 'content_type'):
            valid_ext = ["image/jpeg", "image/png", "image/gif", "image/webp"]
            if gambar.content_type not in valid_ext:
                raise forms.ValidationError("Format file tidak didukung!")
        else:
            return gambar

        # Buka gambar pakai Pillow
        try:
            img = Image.open(gambar)
            img.verify()  # cek apakah gambar valid
        except Exception:
            raise forms.ValidationError("File bukan gambar valid!")

        # Reload gambar untuk pemrosesan ulang
        gambar.seek(0)
        img = Image.open(gambar)

        # Strip metadata dengan menyalin pixel ke gambar baru
        clean_img = Image.new(img.mode, img.size)
        clean_img.putdata(list(img.getdata()))

        # Resize gambar
        max_size = (800, 800)
        clean_img.thumbnail(max_size)

        # Simpan ulang ke buffer untuk hilangkan semua metadata
        buffer = BytesIO()
        clean_img.save(buffer, format=img.format, quality=90)
        buffer.seek(0)

        return ContentFile(buffer.read(), name=gambar.name)