from django.db.models import F
from rest_framework.decorators import api_view
from rest_framework.response import Response

from ..models import BloodStock
from ..serializers.inventory import StockSerializer, StockUpdateSerializer
from ..services.stock_transfers import set_stock
from .helpers import role


@api_view(['GET', 'POST'])
def inventory(request):
    """List or update the current hospital's own stock."""
    role(request, 'hospital')
    if request.method == 'POST':
        serializer = StockUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        stock = set_stock(request.user, serializer.validated_data)
        return Response(StockSerializer(stock).data)

    stocks = BloodStock.objects.filter(hospital=request.user).select_related('hospital')
    return Response(StockSerializer(stocks.order_by('blood_group', 'component'), many=True).data)


@api_view(['GET'])
def find_stock(request):
    """Search only available inventory at other hospitals."""
    role(request, 'hospital')
    stocks = BloodStock.objects.filter(
        hospital__is_active=True, hospital__user_type='hospital',
        units_on_hand__gt=F('units_reserved'),
    ).exclude(hospital=request.user).select_related('hospital')

    for field in ('blood_group', 'component'):
        if request.query_params.get(field):
            stocks = stocks.filter(**{field: request.query_params[field]})
    city = request.query_params.get('city', '').strip()
    if city:
        stocks = stocks.filter(hospital__city__icontains=city)
    return Response(StockSerializer(
        stocks.order_by('hospital__hospital_name', 'blood_group', 'component'), many=True,
    ).data)
