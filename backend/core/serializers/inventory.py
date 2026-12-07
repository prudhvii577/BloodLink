from decimal import Decimal

from rest_framework import serializers

from ..constants import GROUPS, COMPONENTS
from ..models import BloodStock


def validate_quantity(value, allow_zero=False):
    """Use the existing application's half-unit increments."""
    if value < 0 or (not allow_zero and value == 0) or value % Decimal('0.5'):
        raise serializers.ValidationError(
            'Enter a positive quantity in half-unit increments.'
            if not allow_zero else 'Enter zero or a positive quantity in half-unit increments.'
        )
    return value


class StockSerializer(serializers.ModelSerializer):
    hospital_name = serializers.CharField(source='hospital.hospital_name')
    city = serializers.CharField(source='hospital.city')
    units_available = serializers.DecimalField(max_digits=9, decimal_places=2)

    class Meta:
        model = BloodStock
        fields = [
            'id', 'hospital', 'hospital_name', 'city', 'blood_group', 'component',
            'units_on_hand', 'units_reserved', 'units_available', 'updated_at',
        ]
        read_only_fields = fields


class StockUpdateSerializer(serializers.Serializer):
    blood_group = serializers.ChoiceField(choices=GROUPS)
    component = serializers.ChoiceField(choices=COMPONENTS)
    units_on_hand = serializers.DecimalField(max_digits=9, decimal_places=2)

    def validate_units_on_hand(self, value):
        return validate_quantity(value, allow_zero=True)
