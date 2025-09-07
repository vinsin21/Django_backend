from django.db import models


class Job(models.Model):
    # --- Core Information ---
    title = models.CharField(max_length=255)
    companyName = models.CharField(max_length=255)
    location = models.CharField(max_length=255)
    description = models.TextField()
    descriptionHtml = models.TextField(blank=True, null=True)

    # --- Job Details ---
    jobType = models.CharField(max_length=100, blank=True, null=True)
    experienceLevel = models.CharField(max_length=100, blank=True, null=True)
    salary = models.CharField(max_length=100, blank=True, null=True)
    skills = models.JSONField(default=list)

    # --- Source & Application ---
    sourceUrl = models.URLField(max_length=500, unique=True)
    applyUrl = models.URLField(max_length=500)
    sourcePlatform = models.CharField(max_length=50)
    platformId = models.CharField(max_length=100)

    # --- Metadata ---
    companyLogoUrl = models.URLField(max_length=500, blank=True, null=True)
    postedOn = models.DateTimeField(blank=True, null=True)

    # --- Timestamps ---
    createdAt = models.DateTimeField(auto_now_add=True)
    updatedAt = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.title} at {self.companyName}"

    class Meta:
        # Replicates the unique compound index from your Mongoose model
        unique_together = [['platformId', 'sourcePlatform']]
        # Default ordering for queries
        ordering = ['-postedOn']
