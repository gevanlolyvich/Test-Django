from django.shortcuts import render, redirect, get_object_or_404
from .models import Country, Category
from .forms import CountryForm, CategoryForm
import requests

# Country CRUD
def country_list(request):
    countries = Country.objects.all()
    return render(request, 'account/country_list.html', {'countries': countries})

def country_create(request):
    if request.method == 'POST':
        form = CountryForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('country_list')
    else:
        form = CountryForm()
    return render(request, 'account/country_form.html', {'form': form, 'title': 'Add Country'})

def country_update(request, pk):
    country = get_object_or_404(Country, pk=pk)
    if request.method == 'POST':
        form = CountryForm(request.POST, request.FILES, instance=country)
        if form.is_valid():
            form.save()
            return redirect('country_list')
    else:
        form = CountryForm(instance=country)
    return render(request, 'account/country_form.html', {'form': form, 'title': 'Edit Country'})

def country_delete(request, pk):
    country = get_object_or_404(Country, pk=pk)
    country.delete()
    return redirect('country_list')

# Category CRUD
def category_list(request):
    categories = Category.objects.all()
    return render(request, 'account/category_list.html', {'categories': categories})

def category_create(request):
    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('category_list')
    else:
        form = CategoryForm()
    return render(request, 'account/category_form.html', {'form': form, 'title': 'Add Category'})

def category_update(request, pk):
    category = get_object_or_404(Category, pk=pk)
    if request.method == 'POST':
        form = CategoryForm(request.POST, instance=category)
        if form.is_valid():
            form.save()
            return redirect('category_list')
    else:
        form = CategoryForm(instance=category)
    return render(request, 'account/category_form.html', {'form': form, 'title': 'Edit Category'})

def category_delete(request, pk):
    category = get_object_or_404(Category, pk=pk)
    category.delete()
    return redirect('category_list')

def calculator_view(request):
    API_URL = "https://api.binderbyte.com/wilayah/provinsi?api_key=b2fdecaf5d890debc49b9d5f5acb055885e560d487df65d7420eabb353001333"

    countries = Country.objects.all()
    categories = Category.objects.all()
    result = None
    destination_cities = []

    # 🔹 Ambil data provinsi dari API Binderbyte
    try:
        response = requests.get(API_URL)

        data = response.json()
        # print("JSON data:", data)

        if str(data.get("code")) == "200":  # Binderbyte biasanya pakai 'status'
            print("JSON masuk:")
            destination_cities = [
                {
                    "city_id": prov["id"],
                    "city_name": prov["name"],
                }
                for prov in data.get("value", [])
            ]
            print("JSON data:", destination_cities)
        else:
            destination_cities = []
    except Exception as e:
        print("Error ambil data Binderbyte:", e)
        destination_cities = []

    if request.method == "POST":
        origin_id = request.POST.get("origin")
        destination_id = request.POST.get("destination")
        category_id = request.POST.get("category")
        weight = int(request.POST.get("weight", 0))

        # Ambil data
        origin = Country.objects.get(id=origin_id)
        destination_city = next((d for d in destination_cities if str(d["city_id"]) == destination_id), None)
        category = Category.objects.get(id=category_id)
        domestic_price = 0

        # Hitung total harga
        total_price_international = weight * category.price_per_kilo
        total_price = total_price_international + domestic_price

        result = {
            "origin": origin.country_name,
            "destination": destination_city["city_name"] if destination_city else "Unknown",
            "category": category.category_title,
            "international_price": total_price_international,
            "domestic_price": domestic_price,
            "total_price": total_price
        }

    return render(request, "account/calculator.html", {
        "countries": countries,
        "categories": categories,
        "destination_cities": destination_cities,
        "result": result
    })