from django.urls import path
from .views import JobListCreateView, JobDetailView

urlpatterns = [
    # Maps to GET and POST requests for /api/v1/jobs/
    path('jobs/', JobListCreateView.as_view(), name='job-list-create'),

    # Maps to GET requests for /api/v1/jobs/<id>/
    # The <int:pk> part captures the job ID from the URL
    path('jobs/<int:pk>/', JobDetailView.as_view(), name='job-detail'),
]
