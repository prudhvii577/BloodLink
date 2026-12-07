from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.db import transaction, IntegrityError
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework.exceptions import PermissionDenied
from ..models import Pledge
from ..constants import GIVES_TO
from ..serializers import PledgeSerializer
from .helpers import role, eligibility, error, visible


@api_view(['GET', 'POST'])
def pledges(r):
    role(r, 'donor')
    if r.method == 'GET':
        qs = Pledge.objects.filter(donor=r.user).select_related('donor').order_by('-created_at')
        if r.query_params.get('status'):
            qs = qs.filter(status=r.query_params['status'])
        return Response(PledgeSerializer(qs, many=True).data)
    if not r.user.is_eligible:
        raise PermissionDenied(eligibility(r.user))
    try:
        pk = int(r.data.get('request'))
    except (ValueError, TypeError):
        return error('A valid request id is required.')
    try:
        with transaction.atomic():
            obj = get_object_or_404(visible(r.user).select_for_update(), pk=pk)
            if Pledge.objects.filter(request=obj, donor=r.user).exists():
                return error('You already pledged to this request.', 409)
            if obj.blood_group not in GIVES_TO.get(r.user.blood_group, []):
                return error('Your blood group is not compatible.')
            if obj.status not in ('open', 'accepted') or obj.needed_by < timezone.localdate():
                return error('This request is not accepting pledges.')
            p = Pledge.objects.create(request=obj, donor=r.user, blood_group=r.user.blood_group, request_title=obj.title, hospital_name=obj.hospital_name)
            obj.status = 'accepted'
            obj.first_accepted_at = obj.first_accepted_at or timezone.now()
            obj.save(update_fields=['status', 'first_accepted_at'])
    except IntegrityError:
        return error('You already pledged to this request.', 409)
    return Response(PledgeSerializer(p).data, status=201)


@api_view(['GET'])
def pledge_detail(r, pk):
    role(r, 'donor')
    return Response(PledgeSerializer(get_object_or_404(Pledge, pk=pk, donor=r.user)).data)


@api_view(['POST'])
@transaction.atomic
def withdraw(r, pk):
    role(r, 'donor')
    p = get_object_or_404(Pledge.objects.select_for_update(), pk=pk, donor=r.user)
    if p.status != 'pledged':
        return error('Only live pledges can be withdrawn.')
    p.status = 'withdrawn'
    p.save(update_fields=['status'])
    obj = p.request
    if obj and obj.status == 'accepted' and (not obj.pledges.filter(status='pledged').exists()):
        obj.status = 'open'
        obj.save(update_fields=['status'])
    return Response(PledgeSerializer(p).data)
