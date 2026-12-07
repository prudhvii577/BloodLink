from rest_framework import serializers

from ..models import BloodTransfer
from .inventory import validate_quantity


class TransferCreateSerializer(serializers.Serializer):
    stock_id = serializers.IntegerField(min_value=1)
    units = serializers.DecimalField(max_digits=9, decimal_places=2)
    reason = serializers.CharField(max_length=250, required=False, allow_blank=True)

    def validate_units(self, value):
        return validate_quantity(value)


class TransferSerializer(serializers.ModelSerializer):
    sender_name = serializers.CharField(source='sender.hospital_name')
    sender_city = serializers.CharField(source='sender.city')
    receiver_name = serializers.CharField(source='receiver.hospital_name')
    receiver_city = serializers.CharField(source='receiver.city')

    class Meta:
        model = BloodTransfer
        fields = [
            'id', 'sender', 'sender_name', 'sender_city', 'receiver',
            'receiver_name', 'receiver_city', 'blood_group', 'component',
            'units', 'reason', 'status', 'created_at', 'updated_at',
        ]
        read_only_fields = fields
