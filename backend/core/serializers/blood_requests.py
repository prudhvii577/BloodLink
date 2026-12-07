from decimal import Decimal
from django.utils import timezone
from rest_framework import serializers
from ..models import BloodRequest
from ..constants import GIVES_TO


class RequestSerializer(serializers.ModelSerializer):
    units_pledged = serializers.DecimalField(max_digits=9, decimal_places=2, read_only=True)
    pledge_count = serializers.IntegerField(read_only=True)
    donated_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = BloodRequest
        fields = ['id', 'title', 'hospital_name', 'city', 'blood_group', 'component', 'urgency', 'units_needed', 'units_pledged', 'pledge_count', 'donated_count', 'needed_by', 'status', 'imageUrl', 'is_critical', 'contact_name', 'contact_phone', 'ward', 'first_accepted_at', 'created_at', 'hospital']
        read_only_fields = ['hospital', 'hospital_name', 'status', 'first_accepted_at', 'created_at']

    def validate_units_needed(self, v):
        if v <= 0 or v % Decimal('.5'):
            raise serializers.ValidationError('Use positive half-unit increments.')
        return v

    def validate_needed_by(self, v):
        if v < timezone.localdate():
            raise serializers.ValidationError('Needed-by date cannot be in the past.')
        return v

    def validate(self, a):

        def val(k):
            return a.get(k, getattr(self.instance, k, None))
        if val('is_critical') and (not all((val(k) for k in ('contact_name', 'contact_phone', 'ward')))):
            raise serializers.ValidationError('Critical requests require a contact name, phone and ward.')
        return a

    def to_representation(self, obj):
        d = super().to_representation(obj)
        user = self.context['request'].user
        if not obj.is_critical:
            for k in ('contact_name', 'contact_phone', 'ward'):
                d.pop(k, None)
        if user.is_authenticated and user.user_type == 'donor':
            d['can_give'] = obj.blood_group in GIVES_TO.get(user.blood_group, [])
        if self.context.get('hospital_list'):
            d['image_url'] = d.pop('imageUrl')
        return d
