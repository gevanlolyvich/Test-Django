from django import forms
from .models import Country, Category

class CountryForm(forms.ModelForm):
    class Meta:
        model = Country
        fields = '__all__'

class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = '__all__'