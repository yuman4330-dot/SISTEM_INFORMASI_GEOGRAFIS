from django.contrib import admin
from .models import Desa, Geometri, mahasiswa


# 1. Registrasi Model Mahasiswa
@admin.register(mahasiswa)
class MahasiswaAdmin(admin.ModelAdmin):
    list_display = ("nama", "nim")
    search_fields = ("nama", "nim")


# 2. Registrasi Model Desa
@admin.register(Desa)
class DesaAdmin(admin.ModelAdmin):
    list_display = ("nama",)
    search_fields = ("nama",)


# 3. Registrasi Model Geometri (Dengan Pengaturan Read-Only Otomatis)
@admin.register(Geometri)
class GeometriAdmin(admin.ModelAdmin):
    # Kolom yang akan ditampilkan pada tabel daftar Geometri
    list_display = (
        "nama",
        "jenis",
        "kategori",
        "panjang_jalan",
        "luas_wilayah",
        "warna",
    )

    # Filter di samping kanan halaman admin
    list_filter = ("jenis", "kategori")

    # Fitur pencarian berdasarkan nama
    search_fields = ("nama",)

    # MEMBUAT FIELD PERHITUNGAN MENJADI READ-ONLY (Otomatis terisi dari models.py)
    readonly_fields = ("panjang_jalan", "luas_wilayah")

    # Membagi struktur form input di Django Admin
    fieldsets = (
        (
            "Informasi Utama",
            {"fields": ("nama", "jenis", "kategori", "warna")},
        ),
        (
            "Data Spasial / Geometri",
            {
                "fields": ("geometry",),
                "description": "Masukkan data JSON GeoJSON di sini.",
            },
        ),
        (
            "Hasil Kalkulasi Otomatis",
            {
                "fields": ("panjang_jalan", "luas_wilayah"),
                "description": "Field ini dihitung dan diisi secara otomatis oleh sistem saat disimpan.",
            },
        ),
    )