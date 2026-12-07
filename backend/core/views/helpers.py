from rest_framework.response import Response
from rest_framework.exceptions import PermissionDenied, NotAuthenticated, ValidationError
from django.shortcuts import get_object_or_404
from ..models import BloodRequest
from ..serializers import RequestSerializer


def error(msg, code=400):
    return Response({'detail': msg}, status=code)


def role(r, kind):
    if not r.user.is_authenticated:
        raise NotAuthenticated()
    if r.user.user_type != kind:
        raise PermissionDenied('This action is for ' + kind + ' accounts only.')


def eligibility(u):
    return f'You can donate again on {u.next_eligible_on}.'


def tier(u):
    return u.is_authenticated and (u.user_type == 'hospital' or u.is_eligible)


def visible(u):
    qs = BloodRequest.objects.prefetch_related('pledges')
    return qs if tier(u) else qs.filter(is_critical=False)


def own(r, pk):
    role(r, 'hospital')
    return get_object_or_404(BloodRequest, hospital=r.user, pk=pk)


def reqdata(r, obj, **ctx):
    return RequestSerializer(obj, context={'request': r, **ctx}).data


def paginate(r, qs):
    try:
        size = max(1, min(100, int(r.query_params.get('page_size', 5))))
        page = max(1, int(r.query_params.get('page', 1)))
    except ValueError:
        raise ValidationError('Invalid page or page size.')
    count = qs.count()
    pages = (count + size - 1) // size
    if page > max(pages, 1):
        return error('Invalid page.', 404)

    def link(p):
        q = r.query_params.copy()
        q['page'] = p
        return r.build_absolute_uri(r.path + '?' + q.urlencode())
    return Response({'count': count, 'total_pages': pages, 'next': link(page + 1) if page < pages else None, 'previous': link(page - 1) if page > 1 else None, 'results': RequestSerializer(qs[(page - 1) * size:page * size], many=True, context={'request': r}).data})
