from django import forms
from .models import Geometri


class GeometriForm(forms.Form):

    nama = forms.CharField(max_length=100)

    jenis = forms.ChoiceField(
        choices=Geometri.JENIS
    )

    latitude = forms.CharField(
        widget=forms.Textarea(attrs={"rows":5})
    )

    longitude = forms.CharField(
        widget=forms.Textarea(attrs={"rows":5})
    )