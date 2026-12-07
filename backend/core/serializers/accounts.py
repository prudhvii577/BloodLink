from django.utils import timezone
from rest_framework import serializers
from ..models import User


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ['username', 'password', 'email', 'first_name', 'last_name', 'user_type', 'city', 'blood_group', 'last_donation', 'hospital_name', 'phone']

    def validate(self, a):
        role = a.get('user_type', 'donor')
        if not a.get('city'):
            raise serializers.ValidationError({'city': 'City is required.'})
        if role == 'donor' and (not a.get('blood_group')):
            raise serializers.ValidationError({'blood_group': 'Blood group is required.'})
        if role == 'hospital' and (not a.get('hospital_name')):
            raise serializers.ValidationError({'hospital_name': 'Hospital name is required.'})
        if a.get('last_donation') and a['last_donation'] > timezone.localdate():
            raise serializers.ValidationError({'last_donation': 'Date cannot be in the future.'})
        return a

    def create(self, a):
        return User.objects.create_user(**a)


class ProfileSerializer(serializers.ModelSerializer):
    is_eligible = serializers.BooleanField(read_only=True)
    next_eligible_on = serializers.DateField(read_only=True)
    days_until_eligible = serializers.IntegerField(read_only=True)

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'user_type', 'city', 'blood_group', 'last_donation', 'hospital_name', 'phone', 'is_eligible', 'next_eligible_on', 'days_until_eligible']
