from rest_framework.decorators import api_view
from rest_framework.response import Response
from datetime import date
from django.db import transaction
from django.db.models import Q, F
from django.utils import timezone
from ..models import User, BloodRequest
from ..constants import GAP, RECEIVES_FROM
from ..serializers import RequestSerializer, PledgeSerializer
from .helpers import role, own, error, reqdata


@api_view(['GET', 'POST'])
def hospital_requests(r):
    role(r, 'hospital')
    if r.method == 'POST':
        s = RequestSerializer(data=r.data, context={'request': r})
        s.is_valid(raise_exception=True)
        s.save(hospital=r.user, hospital_name=r.user.hospital_name)
        return Response(s.data, status=201)
    return Response(RequestSerializer(BloodRequest.objects.filter(hospital=r.user).prefetch_related('pledges').order_by('-created_at'), many=True, context={'request': r, 'hospital_list': True}).data)


@api_view(['GET', 'PATCH', 'DELETE'])
def hospital_detail(r, pk):
    return hospital_detail_impl(r, pk)


def hospital_detail_impl(r, pk):
    obj = own(r, pk)
    if r.method == 'DELETE':
        if obj.pledges.filter(status='pledged').exists():
            return error('Cancel live pledges before deleting.')
        obj.delete()
        return Response(status=204)
    if r.method == 'PATCH':
        if obj.status not in ('open', 'accepted'):
            return error('Only active requests may be edited.')
        if obj.pledges.exclude(status='withdrawn').exists() and any((k in r.data for k in ('blood_group', 'component', 'city'))):
            return error('Cannot change matching details after a pledge.')
        s = RequestSerializer(obj, data=r.data, partial=True, context={'request': r})
        s.is_valid(raise_exception=True)
        s.save()
        return Response(s.data)
    return Response(reqdata(r, obj))


@api_view(['GET'])
def donors(r, pk):
    obj = own(r, pk)
    try:
        on = date.fromisoformat(r.query_params['on']) if 'on' in r.query_params else timezone.localdate()
    except ValueError:
        return error('Use a valid YYYY-MM-DD date.')
    qs = User.objects.filter(user_type='donor', is_active=True, city=obj.city, blood_group__in=RECEIVES_FROM[obj.blood_group]).filter(Q(last_donation__isnull=True) | Q(last_donation__lte=on - GAP)).order_by(F('last_donation').asc(nulls_first=True), 'username')
    return Response([{'id': u.id, 'username': u.username, 'name': u.get_full_name() or u.username, 'blood_group': u.blood_group, 'city': u.city, 'last_donation': u.last_donation, 'phone': u.phone, 'email': u.email} for u in qs])


@api_view(['GET'])
def hospital_pledges(r, pk):
    obj = own(r, pk)
    return Response(PledgeSerializer(obj.pledges.select_related('donor').order_by('-created_at'), many=True).data)


@api_view(['POST'])
@transaction.atomic
def lifecycle(r, pk, action):
    obj = own(r, pk)
    if action == 'close' and obj.status == 'donated':
        obj.status = 'closed'
    elif action in ('cancel', 'expire') and obj.status in ('open', 'accepted'):
        if action == 'expire' and obj.needed_by >= timezone.localdate():
            return error('Needed-by date has not passed.')
        obj.status = {'cancel': 'cancelled', 'expire': 'expired'}[action]
    else:
        return error('Invalid status transition.')
    obj.pledges.filter(status='pledged').update(status='withdrawn')
    obj.save(update_fields=['status'])
    return Response(reqdata(r, obj))
