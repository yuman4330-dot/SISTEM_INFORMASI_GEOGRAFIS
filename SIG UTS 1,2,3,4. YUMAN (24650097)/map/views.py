from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json

from .models import Geometri

def menu_utama(request):
    return render(
        request,
        "menu.html"
    )


# =========================
# INPUT DATA GEOMETRI
# =========================

def input_data(request):
    if request.method == "POST":
        nama = request.POST["nama"]
        jenis = request.POST["jenis"]
        kategori = request.POST["kategori"]
        
        # ➕ Ambil input panjang jalan & luas wilayah (bisa kosong/opsional)
        panjang_jalan = request.POST.get("panjang_jalan", "").strip() or None
        luas_wilayah = request.POST.get("luas_wilayah", "").strip() or None
        
        try:
            geometry = json.loads(request.POST["geometry"])
        except (json.JSONDecodeError, TypeError, KeyError):
            return render(request, "input.html", {
                "error": "Silakan gambar objek (Point/Polygon/Polyline) di peta terlebih dahulu sebelum disimpan!"
            })

        Geometri.objects.create(
            nama=nama,
            jenis=jenis,
            kategori=kategori,
            geometry=geometry,
            panjang_jalan=panjang_jalan,
            luas_wilayah=luas_wilayah
        )

        return redirect("input")

    return render(
        request,
        "input.html"
    )


# =========================
# HALAMAN PETA
# =========================

def map(request):
    nama_lokasi = Geometri.objects.values_list(
        "nama",
        flat=True
    ).distinct()

    return render(
        request,
        "map.html",
        {
            "nama_lokasi": nama_lokasi
        }
    )


# =========================
# DATA GEOJSON UNTUK LEAFLET
# =========================

def data_peta(request):
    nama = request.GET.get("nama")
    jenis = request.GET.getlist("jenis")
    kategori = request.GET.getlist("kategori") 

    data = Geometri.objects.all()

    if nama:
        data = data.filter(
            nama=nama
        )

    if kategori:
        data = data.filter(
            kategori__in=kategori
        )

    if jenis:
        data = data.filter(
            jenis__in=jenis
        )

    hasil = []

    for d in data:
        hasil.append({
            "type": "Feature",
            "properties": {
                "id": d.id,           # ID dari database
                "nama": d.nama,
                "jenis": d.jenis,
                "kategori": d.kategori,
                "warna": d.warna,     # Field warna
                # ➕ 1. TAMBAHKAN INI AGAR TERKIRIM KE PETA JAVASCRIPT
                "panjang_jalan": d.panjang_jalan,
                "luas_wilayah": d.luas_wilayah,
            },
            "geometry": d.geometry
        })

    return JsonResponse({
        "type": "FeatureCollection",
        "features": hasil
    })


# =========================
# UPDATE WARNA KE DATABASE
# =========================

@csrf_exempt
def update_warna(request):
    if request.method == "POST":
        try:
            body = json.loads(request.body)
            obj_id = body.get("id")
            warna_baru = body.get("warna")

            if obj_id:
                geometri = Geometri.objects.get(id=obj_id)
                geometri.warna = warna_baru
                geometri.save()
                return JsonResponse({"status": "success", "message": "Warna berhasil diperbarui di database!"})
            else:
                return JsonResponse({"status": "error", "message": "ID tidak ditemukan!"}, status=400)
        except Exception as e:
            return JsonResponse({"status": "error", "message": str(e)}, status=500)

    return JsonResponse({"status": "error", "message": "Method not allowed"}, status=405)


# =========================
# EDIT DATA GEOMETRI
# =========================

def edit_data(request, pk):
    geometri = get_object_or_404(Geometri, pk=pk)

    if request.method == "POST":
        nama = request.POST["nama"]
        jenis = request.POST["jenis"]
        kategori = request.POST["kategori"]
        
        # ➕ Ambil input edit panjang jalan & luas wilayah dari form
        panjang_jalan = request.POST.get("panjang_jalan", "").strip() or None
        luas_wilayah = request.POST.get("luas_wilayah", "").strip() or None
        
        try:
            geometry = json.loads(request.POST["geometry"])
        except (json.JSONDecodeError, TypeError, KeyError):
            return render(request, "edit.html", {
                "geometri": geometri,
                "error": "Silakan gambar objek di peta terlebih dahulu sebelum disimpan!"
            })

        geometri.nama = nama
        geometri.jenis = jenis
        geometri.kategori = kategori
        geometri.geometry = geometry
        
        # ➕ Simpan nilai panjang & luas ke objek database
        geometri.panjang_jalan = panjang_jalan
        geometri.luas_wilayah = luas_wilayah
        
        geometri.save()

        return redirect("map")

    geometry_json = json.dumps(geometri.geometry)

    return render(
        request,
        "edit.html",
        {
            "geometri": geometri,
            "geometry_json": geometry_json
        }
    )