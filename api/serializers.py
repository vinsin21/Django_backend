from rest_framework import serializers
from .models import Job


class JobSerializer(serializers.ModelSerializer):
    class Meta:
        model = Job
        # '__all__' means all fields from the model will be included
        fields = '__all__'
