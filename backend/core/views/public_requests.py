from rest_framework.decorators import api_view
from rest_framework.response import Response
from decimal import Decimal, InvalidOperation
from django.db.models import Q
from django.shortcuts import get_object_or_404
from rest_framework.exceptions import PermissionDenied, NotAuthenticated, ValidationError
from ..constants import COMPONENTS, GIVES_TO, RECEIVES_FROM
from ..serializers import RequestSerializer
from .helpers import role, visible, tier, eligibility, paginate, reqdata
from .hospital_requests import hospital_detail_impl


@api_view(['GET'])
def components(r):
    return Response(COMPONENTS)


@api_view(['GET'])
def compatibility(r):
    return Response({'gives_to': GIVES_TO, 'receives_from': RECEIVES_FROM})


@api_view(['GET', 'POST'])
def requests(r):
    if r.method == 'POST':
        role(r, 'hospital')
        s = RequestSerializer(data=r.data, context={'request': r})
        s.is_valid(raise_exception=True)
        s.save(hospital=r.user, hospital_name=r.user.hospital_name)
        return Response(s.data, status=201)
    p = r.query_params
    qs = visible(r.user)
    if p.get('is_critical') == 'true':
        if not r.user.is_authenticated:
            raise NotAuthenticated()
        if not tier(r.user):
            raise PermissionDenied(eligibility(r.user))
        qs = qs.filter(is_critical=True)
    elif p.get('is_critical') == 'false':
        qs = qs.filter(is_critical=False)
    for k in ('component', 'blood_group', 'city', 'urgency', 'status'):
        if p.get(k):
            qs = qs.filter(**{k: p[k]})
    if p.get('search'):
        qs = qs.filter(Q(title__icontains=p['search']) | Q(hospital_name__icontains=p['search']))
    if p.get('min_units'):
        try:
            n = Decimal(p['min_units'])
            assert n.is_finite()
        except (InvalidOperation, AssertionError):
            raise ValidationError('Invalid minimum units.')
        qs = qs.filter(units_needed__gte=n)
    if p.get('compatible') == 'true':
        role(r, 'donor')
        qs = qs.filter(blood_group__in=GIVES_TO.get(r.user.blood_group, []))
    order = p.get('ordering', '-created_at')
    allowed = {'units_needed', 'needed_by', 'created_at', 'title', 'urgency', 'id'}
    return paginate(r, qs.order_by(order if order.lstrip('-') in allowed else '-created_at', 'id'))


@api_view(['GET', 'PATCH', 'DELETE'])
def request_detail(r, pk):
    if r.method == 'GET':
        return Response(reqdata(r, get_object_or_404(visible(r.user), pk=pk)))
    return hospital_detail_impl(r, pk)
