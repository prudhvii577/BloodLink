"""Inventory changes and transfer status updates belong in one transaction."""

from decimal import Decimal

from django.db import transaction
from django.db.models import F
from django.utils import timezone
from rest_framework.exceptions import PermissionDenied, ValidationError

from ..models import BloodStock, BloodTransfer

# Keep permission, status and next state in one readable transition table.
TRANSITIONS = {
    'approve': ('sender', ('pending',), 'approved'),
    'reject': ('sender', ('pending',), 'rejected'),
    'dispatch': ('sender', ('approved',), 'dispatched'),
    'receive': ('receiver', ('dispatched',), 'completed'),
    'cancel': ('receiver', ('pending', 'approved'), 'cancelled'),
}
MAX_UNITS = Decimal('9999999.99')


@transaction.atomic
def set_stock(hospital, data):
    """Set physical stock without removing any units already reserved."""
    stock, _ = BloodStock.objects.get_or_create(
        hospital=hospital, blood_group=data['blood_group'],
        component=data['component'],
    )
    updated = BloodStock.objects.filter(
        pk=stock.pk, units_reserved__lte=data['units_on_hand']
    ).update(units_on_hand=data['units_on_hand'], updated_at=timezone.now())
    if not updated:
        raise ValidationError('Stock cannot be lower than reserved units.')
    stock.refresh_from_db()
    return stock


@transaction.atomic
def transition_transfer(transfer, action, actor):
    """Only the designated hospital can make each transition.

    Conditional database updates prevent duplicate actions and over-reservation.
    A failed inventory update rolls back the status change automatically.
    """
    if action not in TRANSITIONS:
        raise ValidationError('Unknown transfer action.')
    actor_field, allowed_statuses, next_status = TRANSITIONS[action]
    if getattr(transfer, f'{actor_field}_id') != actor.id:
        raise PermissionDenied('Only the designated hospital may perform this action.')
    previous_status = transfer.status
    if previous_status not in allowed_statuses:
        raise ValidationError('This action is not allowed for the current status.')

    changed = BloodTransfer.objects.filter(
        pk=transfer.pk, status=previous_status
    ).update(status=next_status, updated_at=timezone.now())
    if not changed:
        raise ValidationError('Transfer status changed. Refresh and try again.')

    quantity = transfer.units
    source = BloodStock.objects.filter(
        hospital_id=transfer.sender_id, blood_group=transfer.blood_group,
        component=transfer.component,
    )
    now = timezone.now()

    if action == 'approve':
        updated = source.filter(
            units_on_hand__gte=F('units_reserved') + quantity
        ).update(units_reserved=F('units_reserved') + quantity, updated_at=now)
        if not updated:
            raise ValidationError('Not enough available stock to approve this request.')

    elif action == 'dispatch':
        updated = source.filter(units_reserved__gte=quantity).update(
            units_on_hand=F('units_on_hand') - quantity,
            units_reserved=F('units_reserved') - quantity,
            updated_at=now,
        )
        if not updated:
            raise ValidationError('Reserved stock could not be dispatched.')

    elif action == 'cancel' and previous_status == 'approved':
        updated = source.filter(units_reserved__gte=quantity).update(
            units_reserved=F('units_reserved') - quantity, updated_at=now
        )
        if not updated:
            raise ValidationError('Reserved stock could not be released.')

    elif action == 'receive':
        destination, _ = BloodStock.objects.get_or_create(
            hospital_id=transfer.receiver_id, blood_group=transfer.blood_group,
            component=transfer.component,
        )
        updated = BloodStock.objects.filter(
            pk=destination.pk, units_on_hand__lte=MAX_UNITS - quantity
        ).update(units_on_hand=F('units_on_hand') + quantity, updated_at=now)
        if not updated:
            raise ValidationError('Receiving inventory exceeds its storage limit.')

    transfer.refresh_from_db()
    return transfer
