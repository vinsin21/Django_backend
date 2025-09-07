from django.contrib import admin
from django.urls import path, include  # Make sure 'include' is imported

urlpatterns = [
    path('admin/', admin.site.urls),

    # This line includes all URLs from api/urls.py under the 'api/v1/' prefix
    # This makes your Django URL structure match your original Express API
    path('api/v1/', include('api.urls')),
]
