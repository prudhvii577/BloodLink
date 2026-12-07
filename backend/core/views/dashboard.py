from rest_framework.decorators import api_view
from rest_framework.response import Response
from datetime import timedelta
from decimal import Decimal
from django.utils import timezone
from ..models import BloodRequest, Pledge
from ..constants import GROUPS, COMPONENTS
from .helpers import role


@api_view(['GET'])
def dashboard(r):
    role(r, 'hospital')
    qs = BloodRequest.objects.filter(hospital=r.user)
    ps = Pledge.objects.filter(request__hospital=r.user)
    total = qs.count()
    donated = ps.filter(status='donated')
    accepted = qs.exclude(first_accepted_at=None)
    durations = [(x.first_accepted_at - x.created_at).total_seconds() / 3600 for x in accepted]
    today = timezone.localdate()
    statuses = {k: qs.filter(status=k).count() for k in ['open', 'accepted', 'donated', 'closed', 'expired', 'cancelled']}
    bars = []
    for i in range(6, -1, -1):
        d = today - timedelta(days=i)
        bars.append({'date': d.isoformat(), 'posted': qs.filter(created_at__date=d).count(), 'accepted': qs.filter(first_accepted_at__date=d).count()})
    return Response({'total_requests': total, 'open_requests': statuses['open'], 'accepted_requests': statuses['accepted'], 'donated_requests': statuses['donated'], 'closed_requests': statuses['closed'], 'expired_requests': statuses['expired'], 'cancelled_requests': statuses['cancelled'], 'donors_reached': ps.values('donor').distinct().count(), 'units_donated': f'{sum((p.units for p in donated), Decimal(0)):.2f}', 'avg_hours_to_first_acceptance': f'{(sum(durations) / len(durations) if durations else 0):.2f}', 'acceptance_rate': f'{(accepted.count() * 100 / total if total else 0):.2f}', 'daily_activity': bars, 'status_breakdown': statuses, 'components': {k: qs.filter(component=k).count() for k in COMPONENTS}, 'blood_groups': {k: qs.filter(blood_group=k).count() for k in GROUPS}})
