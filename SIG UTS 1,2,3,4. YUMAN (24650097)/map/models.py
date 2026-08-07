import json
import math
from django.db import models


class mahasiswa(models.Model):
    nama = models.CharField(max_length=100)
    nim = models.CharField(max_length=10)

    def __str__(self):
        return f"{self.nama} - {self.nim}"


class Desa(models.Model):
    nama = models.CharField(max_length=100)

    def __str__(self):
        return self.nama


class Geometri(models.Model):
    JENIS = (
        ("Point", "Point"),
        ("Polygon", "Polygon"),
        ("Polyline", "Polyline"),
    )

    KATEGORI_CHOICES = (
        ("kampus", "Kampus"),
        ("mesjid", "Mesjid"),
        ("sekolah", "Sekolah"),
        ("rumahsakit", "Rumah Sakit"),
        ("wisata", "Wisata"),
        ("gereja", "Gereja"),
        ("kantorkelurahan", "Kantor Kelurahan"),
        ("apotik", "Apotik"),
        ("pasar", "Pasar"),
        ("restoran", "Restoran"),
    )

    WARNA_CHOICES = (
        ("#0000FF", "Biru"),
        ("#FF0000", "Merah"),
        ("#008000", "Hijau"),
        ("#FFFF00", "Kuning"),
        ("#800080", "Ungu"),
        ("#FFA500", "Oranye"),
        ("#00FFFF", "Sian (Cyan)"),
        ("#FF00FF", "Magenta"),
        ("#000000", "Hitam"),
        ("#808080", "Abu-abu"),
    )

    nama = models.CharField(max_length=100)
    jenis = models.CharField(max_length=20, choices=JENIS)
    kategori = models.CharField(
        max_length=50, choices=KATEGORI_CHOICES, default="kampus"
    )
    geometry = models.JSONField()

    warna = models.CharField(
        max_length=20,
        choices=WARNA_CHOICES,
        default="#0000FF",
        null=True,
        blank=True,
    )

    panjang_jalan = models.CharField(
        max_length=100,
        null=True,
        blank=True,
        help_text="Otomatis terisi jika jenis Polyline",
    )
    luas_wilayah = models.CharField(
        max_length=100,
        null=True,
        blank=True,
        help_text="Otomatis terisi jika jenis Polygon",
    )

    # 🔄 FUNGSI OTOMATIS SAAT SIMPAN DATA
    def save(self, *args, **kwargs):
        if self.geometry:
            try:
                geom_data = (
                    json.loads(self.geometry)
                    if isinstance(self.geometry, str)
                    else self.geometry
                )
                coords = geom_data.get("coordinates", [])

                if self.jenis == "Polyline":
                    total_m = self._hitung_panjang_polyline(coords)
                    if total_m >= 1000:
                        self.panjang_jalan = (
                            f"{total_m/1000:.2f} km ({total_m:.0f} m)"
                        )
                    else:
                        self.panjang_jalan = f"{total_m:.0f} meter"
                    self.luas_wilayah = None  # Reset jika bukan polygon

                elif self.jenis == "Polygon":
                    total_m2 = self._hitung_luas_polygon(coords)
                    hektar = total_m2 / 10000
                    if total_m2 >= 10000:
                        self.luas_wilayah = (
                            f"{hektar:.2f} Ha ({total_m2:,.0f} m²)"
                        )
                    else:
                        self.luas_wilayah = f"{total_m2:.0f} m²"
                    self.panjang_jalan = None  # Reset jika bukan polyline

                elif self.jenis == "Point":
                    self.panjang_jalan = None
                    self.luas_wilayah = None

            except Exception as e:
                print("Gagal menghitung geometri:", e)

        super().save(*args, **kwargs)

    # Hitung Jarak Polyline (Haversine Formula)
    def _hitung_panjang_polyline(self, coords):

        total_dist = 0
        # Menyiapkan variabel penampung awal untuk menampung total jarak, dimulai dari angka 0.

        R = 6378137
        # Menentukan nilai jari-jari rata-rata bumi dalam satuan meter (6.378.137 meter / 6.378 km).

        if len(coords) > 0 and isinstance(coords[0][0], list):
            # Mengecek apakah format koordinat terbungkus dalam list bertingkat/nested ganda (format GeoJSON).

            coords = coords[0]
            # Mengambil isi list bagian dalamnya agar langsung berisi daftar pasangan koordinat [Longitude, Latitude].

        for i in range(len(coords) - 1):
            # Melakukan perulangan (loop) untuk menghitung jarak dari titik awal sampai titik sebelum akhir (berpasangan).

            lon1, lat1 = coords[i]
            # Memisahkan koordinat titik awal/saat ini menjadi Longitude (garis bujur) dan Latitude (garis lintang).

            lon2, lat2 = coords[i + 1]
            # Memisahkan koordinat titik tujuan/berikutnya menjadi Longitude (garis bujur) dan Latitude (garis lintang).

            dlat = math.radians(lat2 - lat1)
            # Menghitung selisih Latitude antara titik 1 dan titik 2, lalu diubah dari satuan derajat ke radian.

            dlon = math.radians(lon2 - lon1)
            # Menghitung selisih Longitude antara titik 1 dan titik 2, lalu diubah dari satuan derajat ke radian.

            a = (
                math.sin(dlat / 2) ** 2
                + math.cos(math.radians(lat1))
                * math.cos(math.radians(lat2))
                * math.sin(dlon / 2) ** 2
            )
            # Menghitung jarak kuadrat tali busur imajiner (rumus Haversine bagian 1) menggunakan matematika trigonometri.

            c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
            # Menghitung besar sudut kelengkungan permukaan bumi (rumus Haversine bagian 2) antara dua titik tersebut.

            total_dist += R * c
            # Mengalikan sudut (c) dengan jari-jari bumi (R) untuk mendapatkan meter, lalu ditambahkan ke total_dist.

        return total_dist
        # Mengembalikan hasil kalkulasi akhir berupa angka total panjang jalan/garis dalam satuan meter.

   # Hitung Luas Polygon (Spherical Excess Area)
    def _hitung_luas_polygon(self, coords):

        ring = coords[0] if isinstance(coords[0][0], list) else coords
        # Menyiapkan urutan titik koordinat terluar; jika formatnya bertingkat/nested list, ambil list dalamnya saja.

        R = 6378137
        # Menentukan jari-jari rata-rata bumi dalam satuan meter (6.378.137 meter) berdasarkan standar WGS 84.

        area = 0
        # Menyiapkan variabel penampung awal untuk menghitung total luas, dimulai dari angka 0.

        if len(ring) > 2:
            # Memastikan bidang memiliki minimal 3 titik koordinat agar bisa membentuk wilayah tertutup (Polygon).

            for i in range(len(ring)):
                # Melakukan perulangan (loop) untuk mengelilingi setiap garis batas wilayah titik demi titik.

                p1 = ring[i]
                # Mengambil titik koordinat sudut saat ini (titik ke-i) yang berisi [Longitude, Latitude].

                p2 = ring[(i + 1) % len(ring)]
                # Mengambil titik koordinat berikutnya; '% len(ring)' memastikan titik terakhir kembali terhubung ke titik pertama.

                radP1Lat = math.radians(p1[1])
                # Mengubah posisi Latitude (garis lintang) titik pertama dari satuan derajat menjadi radian.

                radP2Lat = math.radians(p2[1])
                # Mengubah posisi Latitude (garis lintang) titik kedua dari satuan derajat menjadi radian.

                radP1Lng = math.radians(p1[0])
                # Mengubah posisi Longitude (garis bujur) titik pertama dari satuan derajat menjadi radian.

                radP2Lng = math.radians(p2[0])
                # Mengubah posisi Longitude (garis bujur) titik kedua dari satuan derajat menjadi radian.

                area += (radP2Lng - radP1Lng) * (
                    2 + math.sin(radP1Lat) + math.sin(radP2Lat)
                )
                # Menhitung potongan segmen luas berdasarkan selisih bujur dan kelengkungan lintang bumi, lalu dijumlahkan ke 'area'.

            area = abs(area * R * R / 2)
            # Mengalikan hasil penjumlahan dengan setengah kuadrat jari-jari bumi dan diubah ke nilai positif (abs) untuk mendapat meter persegi.

        return area
        # Mengembalikan hasil kalkulasi luas akhir dalam satuan meter persegi (m²).

    def __str__(self):
        return f"{self.nama} ({self.jenis}) - {self.kategori}"