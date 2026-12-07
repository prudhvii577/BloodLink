from django.db.models import Q
from django.shortcuts import get_object_or_404
from rest_framework.decorators import api_view
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response

from ..models import BloodStock, BloodTransfer
from ..serializers.transfers import TransferCreateSerializer, TransferSerializer
from ..services.stock_transfers import transition_transfer
from .helpers import role


@api_view(['GET', 'POST'])
def transfers(request):
    role(request, 'hospital')
    if request.method == 'POST':
        serializer = TransferCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        stock = get_object_or_404(
            BloodStock.objects.select_related('hospital'),
            pk=data['stock_id'], hospital__is_active=True, hospital__user_type='hospital',
        )
        if stock.hospital_id == request.user.id:
            raise ValidationError('Choose stock from another hospital.')
        if data['units'] > stock.units_available:
            raise ValidationError('Requested units exceed available stock.')

        # Pending requests do not reserve stock. Approval checks stock again.
        transfer = BloodTransfer.objects.create(
            sender=stock.hospital, receiver=request.user,
            blood_group=stock.blood_group, component=stock.component,
            units=data['units'], reason=data.get('reason', ''),
        )
        return Response(TransferSerializer(transfer).data, status=201)

    items = BloodTransfer.objects.filter(
        Q(sender=request.user) | Q(receiver=request.user)
    ).select_related('sender', 'receiver')

    # "Incoming" is a request made to this hospital; "outgoing" was made by it.
    direction = request.query_params.get('direction')
    if direction == 'incoming':
        items = items.filter(sender=request.user)
    elif direction == 'outgoing':
        items = items.filter(receiver=request.user)
    if request.query_params.get('status'):
        items = items.filter(status=request.query_params['status'])
    return Response(TransferSerializer(items, many=True).data)


@api_view(['POST'])
def transfer_action(request, pk, action):
    role(request, 'hospital')
    transfer = get_object_or_404(
        BloodTransfer.objects.filter(Q(sender=request.user) | Q(receiver=request.user)),
        pk=pk,
    )
    transfer = transition_transfer(transfer, action, request.user)
    return Response(TransferSerializer(transfer).data)
