from rest_framework import serializers
from organizations.models import Organization


class OrganizationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Organization
        fields = ['id', 'name', 'code',
                  'is_active', 'language', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']
