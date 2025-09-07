from django.db import IntegrityError
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination
from .models import Job
from .serializers import JobSerializer
from .filters import JobFilter
from datetime import datetime

# --- Custom Paginator ---
# This creates the exact same JSON response structure for pagination as your Express app.


class CustomJobPagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = 'limit'  # Allows client to set page size via ?limit=
    max_page_size = 100

    def get_paginated_response(self, data):
        return Response({
            'totalJobs': self.page.paginator.count,
            'totalPages': self.page.paginator.num_pages,
            'currentPage': self.page.number,
            'jobs': data
        })

# --- Mapper Functions ---
# These are the Python equivalents of your JavaScript mapper functions.


def map_linkedin_data(linkedin_job):
    return {
        'title': linkedin_job.get('title'),
        'companyName': linkedin_job.get('companyName'),
        'location': linkedin_job.get('location'),
        'description': linkedin_job.get('description'),
        'descriptionHtml': linkedin_job.get('descriptionHtml'),
        'sourceUrl': linkedin_job.get('jobUrl'),
        'applyUrl': linkedin_job.get('applyUrl'),
        'platformId': linkedin_job.get('id'),
        'sourcePlatform': "LinkedIn",
        'jobType': linkedin_job.get('contractType'),
        'experienceLevel': linkedin_job.get('experienceLevel'),
        'salary': linkedin_job.get('salary'),
        'postedOn': datetime.fromisoformat(linkedin_job['publishedAt'].replace('Z', '+00:00')) if linkedin_job.get('publishedAt') else None,
        'skills': [],
    }


def map_indeed_data(indeed_job):
    job_type_list = indeed_job.get('jobType', [])
    return {
        'title': indeed_job.get('positionName'),
        'companyName': indeed_job.get('company'),
        'location': indeed_job.get('location'),
        'description': indeed_job.get('description'),
        'descriptionHtml': indeed_job.get('descriptionHTML'),
        'sourceUrl': indeed_job.get('url'),
        'applyUrl': indeed_job.get('externalApplyLink'),
        'platformId': indeed_job.get('id'),
        'sourcePlatform': "Indeed",
        'jobType': ", ".join(job_type_list) if job_type_list else None,
        'companyLogoUrl': indeed_job.get('companyInfo', {}).get('companyLogo'),
        'postedOn': datetime.fromisoformat(indeed_job['postingDateParsed'].replace('Z', '+00:00')) if indeed_job.get('postingDateParsed') else None,
        'salary': indeed_job.get('salary'),
        'skills': [],
    }

# --- API Views ---

# View for GET (List/Filter) and POST (Bulk Create) -> /api/v1/jobs/


class JobListCreateView(generics.ListCreateAPIView):
    queryset = Job.objects.all()
    serializer_class = JobSerializer
    pagination_class = CustomJobPagination
    filterset_class = JobFilter

    def create(self, request, *args, **kwargs):
        platform = request.data.get('platform', '').lower()
        raw_jobs = request.data.get('rawJobs', [])

        if not platform or not raw_jobs:
            return Response(
                {"error": "Both 'platform' and 'rawJobs' are required."},
                status=status.HTTP_400_BAD_REQUEST
            )

        if platform == 'linkedin':
            mapper = map_linkedin_data
        elif platform == 'indeed':
            mapper = map_indeed_data
        else:
            return Response(
                {"error": f"Platform '{platform}' is not supported."},
                status=status.HTTP_400_BAD_REQUEST
            )

        processed_jobs = [mapper(job) for job in raw_jobs]

        # The 'many=True' flag tells the serializer we are sending a list of items.
        serializer = self.get_serializer(data=processed_jobs, many=True)
        serializer.is_valid(raise_exception=True)

        try:
            self.perform_create(serializer)
            return Response(
                {"detail": f"Successfully added {len(serializer.data)} new jobs from {platform}."},
                status=status.HTTP_201_CREATED
            )
        except IntegrityError:
            # This catches duplicate key errors, same as your Express app.
            return Response(
                {"detail": "Operation completed. Duplicates were ignored."},
                status=status.HTTP_200_OK
            )

# View for GET (Retrieve by ID) -> /api/v1/jobs/<id>/


class JobDetailView(generics.RetrieveAPIView):
    queryset = Job.objects.all()
    serializer_class = JobSerializer
    # 'pk' is the default name for the ID in the URL (primary key)
