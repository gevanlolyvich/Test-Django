# crud_country/views_api.py
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import Country, Category
import requests
import json

# Konfigurasi RajaOngkir
API_KEY = "b2fdecaf5d890debc49b9d5f5acb055885e560d487df65d7420eabb353001333"
BASE_URL = "https://api.binderbyte.com/v1"

# a. Search Origin Country
def search_countries(request):
    search = request.GET.get('search', '')
    countries = Country.objects.filter(country_name__icontains=search)
    data = [
        {
            "id": c.id,
            "name": c.country_name,
            "currency": c.country_currency
        }
        for c in countries
    ]
    return JsonResponse(data, safe=False)


# b. Search Category by Country
def search_categories(request):
    country_id = request.GET.get('country_id')
    search = request.GET.get('search', '')

    if not country_id:
        return JsonResponse({"error": "country_id is required"}, status=400)

    categories = Category.objects.filter(
        country_id=country_id,
        category_title__icontains=search
    )
    data = [
        {
            "id": cat.id,
            "category_title": cat.category_title,
            "price_per_kilo": float(cat.price_per_kilo)
        }
        for cat in categories
    ]
    return JsonResponse(data, safe=False)


# c. Search Destination City (pakai Binderbyte)
def search_destination(request):
    city_search = request.GET.get('search', '')
    province_id = request.GET.get('province_id')

    if not province_id:
        return JsonResponse({"error": "province_id is required"}, status=400)

    url = f"{BASE_URL}/wilayah/kabupaten"
    params = {
        "api_key": API_KEY,
        "id_provinsi": province_id
    }
    response = requests.get(url, params=params)

    try:
        data = response.json()
    except json.JSONDecodeError:
        return JsonResponse({"error": "Response is not valid JSON", "raw": response.text}, status=500)

    if str(data.get("code")) != "200":
        return JsonResponse({"error": data.get("messages", "API request failed")}, status=500)

    results = [
        {
            "city_id": city["id"],
            "city_name": city["name"],
            "province_id": city["id_provinsi"]
        }
        for city in data.get("value", [])
        if city_search.lower() in city["name"].lower()
    ]

    if not results:
        return JsonResponse({"error": "Destination not found"}, status=404)

    return JsonResponse(results, safe=False)
    

# d. Calculate Freight
@csrf_exempt
def calculate_freight(request):
    if request.method != "POST":
        return JsonResponse({"error": "Only POST method allowed"}, status=405)

    # Parsing body JSON
    try:
        body = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON"}, status=400)

    # Ambil parameter
    country_id = body.get("country_id")
    category_id = body.get("category_id")
    origin = body.get("origin")
    destination = body.get("destination")
    weight = body.get("weight")
    courier = body.get("courier", "jne")

    # Validasi input
    if not all([country_id, category_id, origin, destination, weight]):
        return JsonResponse({"error": "Missing required fields"}, status=400)

    try:
        weight = int(weight)
    except ValueError:
        return JsonResponse({"error": "Weight must be an integer"}, status=400)

    # Cari category (untuk harga internasional dari DB)
    try:
        category = Category.objects.get(id=category_id, country_id=country_id)
    except Category.DoesNotExist:
        return JsonResponse({"error": "Category not found"}, status=404)

    # Hitung harga internasional (berdasarkan DB)
    international_price = (weight / 1000) * float(category.price_per_kilo)

    # Request ke Binderbyte (domestik cost)
    url = f"{BASE_URL}/cost"
    params = {
        "api_key": API_KEY,
        "origin": origin,
        "destination": destination,
        "weight": weight,
        "courier": courier
    }

    try:
        response = requests.get(url, params=params, timeout=10)
        data = response.json()
    except requests.RequestException as e:
        return JsonResponse({"error": f"Request error: {str(e)}"}, status=500)
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid response from Binderbyte", "raw": response.text}, status=500)

    # Cek status response Binderbyte
    if str(data.get("status")) != "200":
        return JsonResponse({
            "error": data.get("message", "Failed to get cost"),
            "raw": data
        }, status=500)

    # Ambil domestic price
    domestic_price = 0
    try:
        if "costs" in data.get("cost", [])[0]:
            domestic_price = data["cost"][0]["costs"][0]["cost"]
    except Exception:
        domestic_price = 0

    # Hitung total
    total_price = international_price + domestic_price

    # Response final
    result = {
        "origin": origin,
        "destination": destination,
        "category_name": category.category_title,
        "international_price": international_price,
        "domestic_price": domestic_price,
        "total_price": total_price,
        "raw_response": data  # debug
    }

    return JsonResponse(result, safe=False)