from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone
from ..models import User, Pledge
from ..serializers import PledgeSerializer
from .helpers import role, error, eligibility


@api_view(['POST'])
@transaction.atomic
def donate(r, pk):
    role(r, 'hospital')
    p = get_object_or_404(Pledge.objects.select_for_update(), pk=pk, request__hospital=r.user)
    obj = p.request
    u = User.objects.select_for_update().get(pk=p.donor_id)
    if p.status != 'pledged' or obj.status not in ('accepted', 'donated'):
        return error('This pledge cannot be recorded.')
    if not u.is_eligible:
        return error(eligibility(u), 403)
    p.status = 'donated'
    p.donated_at = timezone.now()
    p.save(update_fields=['status', 'donated_at'])
    obj.status = 'donated'
    obj.save(update_fields=['status'])
    u.last_donation = timezone.localdate()
    u.save(update_fields=['last_donation'])
    return Response(PledgeSerializer(p).data)
