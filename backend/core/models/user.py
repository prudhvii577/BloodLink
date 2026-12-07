from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone
from ..constants import GROUPS, GAP, choices


class User(AbstractUser):
    user_type = models.CharField(max_length=8, choices=choices(['donor', 'hospital']), default='donor')
    city = models.CharField(max_length=100, blank=True)
    blood_group = models.CharField(max_length=3, choices=choices(GROUPS), blank=True)
    last_donation = models.DateField(null=True, blank=True)
    hospital_name = models.CharField(max_length=150, blank=True)
    phone = models.CharField(max_length=30, blank=True)

    # Eligibility is derived from last_donation; never persisted in a column.
    @property
    def next_eligible_on(self):
        return self.last_donation + GAP if self.last_donation else None

    @property
    def days_until_eligible(self):
        return max(0, (self.next_eligible_on - timezone.localdate()).days) if self.next_eligible_on else 0

    @property
    def is_eligible(self):
        return self.user_type == 'donor' and self.days_until_eligible == 0
