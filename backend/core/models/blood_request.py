from decimal import Decimal
from django.db import models
from ..constants import GROUPS, COMPONENTS, choices
from .user import User


class BloodRequest(models.Model):
    title = models.CharField(max_length=200)
    hospital_name = models.CharField(max_length=150)
    city = models.CharField(max_length=100)
    blood_group = models.CharField(max_length=3, choices=choices(GROUPS))
    component = models.CharField(max_length=30, choices=choices(COMPONENTS))
    urgency = models.CharField(max_length=12, choices=choices(['routine', 'urgent', 'emergency']))
    units_needed = models.DecimalField(max_digits=7, decimal_places=2)
    needed_by = models.DateField()
    imageUrl = models.URLField(max_length=500, blank=True)
    is_critical = models.BooleanField(default=False)
    contact_name = models.CharField(max_length=120, blank=True)
    contact_phone = models.CharField(max_length=30, blank=True)
    ward = models.CharField(max_length=100, blank=True)
    status = models.CharField(max_length=12, choices=choices(['open', 'accepted', 'donated', 'closed', 'expired', 'cancelled']), default='open')
    first_accepted_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    hospital = models.ForeignKey(User, on_delete=models.CASCADE, related_name='blood_requests')

    @property
    def units_pledged(self):
        return sum((p.units for p in self.pledges.all() if p.status in ('pledged', 'donated')), Decimal('0.00'))

    @property
    def pledge_count(self):
        return sum((p.status == 'pledged' for p in self.pledges.all()))

    @property
    def donated_count(self):
        return sum((p.status == 'donated' for p in self.pledges.all()))

    def __str__(self):
        return self.title
