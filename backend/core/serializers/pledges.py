from rest_framework import serializers
from ..models import Pledge


class PledgeSerializer(serializers.ModelSerializer):
    donor_name = serializers.CharField(source='donor.username', read_only=True)

    class Meta:
        model = Pledge
        fields = ['id', 'request', 'donor', 'donor_name', 'units', 'status', 'blood_group', 'request_title', 'hospital_name', 'donated_at', 'created_at']
