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
    if request.method == "POST":
        try:
            body = json.loads(request.body)
            origin = body.get("origin")         # city_id asal
            destination = body.get("destination") # city_id tujuan
            weight = int(body.get("weight", 0))   # dalam gram
            courier = body.get("courier", "jne")

            if not all([origin, destination, weight]):
                return JsonResponse({"error": "Missing required fields"}, status=400)

            url = f"{BASE_URL}/cost"
            payload = {
                "api_key": API_KEY,
                "origin": origin,
                "destination": destination,
                "weight": weight,
                "courier": courier
            }
            response = requests.post(url, data=payload)

            try:
                data = response.json()
            except json.JSONDecodeError:
                return JsonResponse({
                    "error": "Response is not valid JSON",
                    "raw": response.text
                }, status=500)

            if str(data.get("status")) != "200":
                return JsonResponse({
                    "error": data.get("message", "Failed to get cost")
                }, status=500)

            return JsonResponse(data, safe=False)

        except json.JSONDecodeError:
            return JsonResponse({"error": "Invalid JSON"}, status=400)
    else:
        return JsonResponse({"error": "Only POST method allowed"}, status=405)