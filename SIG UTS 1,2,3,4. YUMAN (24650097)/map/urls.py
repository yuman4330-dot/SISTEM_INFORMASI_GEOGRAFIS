from django.urls import path
from . import views

urlpatterns = [
    path("", views.menu_utama, name="menu"),
    path("input/", views.input_data, name="input"),
    path("map/", views.map, name="map"),
    path("data/", views.data_peta, name="data"),
    path("edit/<int:pk>/", views.edit_data, name="edit_data"),
    path("update-warna/", views.update_warna, name="update_warna"),
]