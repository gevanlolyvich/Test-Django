<!-- Penjelasan APP -->
Aplikasi monolith Django + REST API untuk login/register (email & password), CRUD Country & Category.
Menggunakan dashboard template untuk interface admin dan API dengan token authentication untuk integrasi.

<!-- fitur -->
 - Login & register via email/password (Django Template & API dengan token auth).
 - CRUD Country dan Category via dashboard template.
 - API pencarian:
    /api/countries?search={}
    /api/categories?country_id={}&search={}
    /api/destination?search={}

<!-- requirement -->
install: 
Python 3.10+
Django 4.x
Django REST Framework
Requests

daftar akun untuk dapat API KEY:
lalu ubah API_KEY di crud_country -> views_api 
https://dashboard.binderbyte.com/


<!-- cara install django-->
python -m pip install Django
<!-- migration database -->
python manage.py migrate
<!-- Install Django REST Framework -->
python -m pip install djangorestframework
<!-- Install Requests -->
python -m pip install requests
<!-- menjalankan code -->
python manage.py runserver


<!-- pengetesan API dengan menggunakan postman -->
<!-- account -->
POST http://127.0.0.1:8000/accounts/api/login/
{
  "username": "test",
  "password": "rahasia"
}

POST http://127.0.0.1:8000/accounts/api/register/
{
  "username": "test",
  "email": "test@gmail.com",
  "password": "rahasia",
  "password2": "rahasia"
}

<!-- search country & category -->
GET http://127.0.0.1:8000/api/countries?search=china
GET http://127.0.0.1:8000/api/categories?country_id=3&search=laptop
GET http://127.0.0.1:8000/api/destination?search=karo&province_id=12


<!-- Dashboard (Monolith) -->
Login dengan akun yang sudah diregister maka akan masuk kebagian halaman crud
CRUD Country & Category langsung dari halaman dashboard


<!-- setting.py -->
masukan: 
- import os

- INSTALLED_APPS = [
    ...,
    'rest_framework',
    'rest_framework.authtoken',
    'accounts',
    'crud_country',
]

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [os.path.join(BASE_DIR, 'templates')],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework.authentication.TokenAuthentication',
    ]
}
