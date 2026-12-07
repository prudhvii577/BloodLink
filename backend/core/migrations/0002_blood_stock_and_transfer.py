from decimal import Decimal

from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


GROUPS = [(g, g) for g in ['O-', 'O+', 'A-', 'A+', 'B-', 'B+', 'AB-', 'AB+']]
COMPONENTS = [(c, c) for c in ['Cryoprecipitate', 'Packed Red Cells', 'Plasma', 'Platelets', 'Whole Blood']]
STATUSES = [(s, s) for s in ['pending', 'approved', 'dispatched', 'completed', 'rejected', 'cancelled']]


class Migration(migrations.Migration):
    dependencies = [('core', '0001_initial')]

    operations = [
        migrations.CreateModel(
            name='BloodStock',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('blood_group', models.CharField(choices=GROUPS, max_length=3)),
                ('component', models.CharField(choices=COMPONENTS, max_length=30)),
                ('units_on_hand', models.DecimalField(decimal_places=2, default=Decimal('0.00'), max_digits=9)),
                ('units_reserved', models.DecimalField(decimal_places=2, default=Decimal('0.00'), max_digits=9)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('hospital', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='blood_stock', to=settings.AUTH_USER_MODEL)),
            ],
            options={'constraints': [
                models.UniqueConstraint(fields=('hospital', 'blood_group', 'component'), name='unique_hospital_blood_stock'),
                models.CheckConstraint(condition=models.Q(units_reserved__gte=0) & models.Q(units_on_hand__gte=models.F('units_reserved')), name='valid_blood_stock_quantities'),
            ]},
        ),
        migrations.CreateModel(
            name='BloodTransfer',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('blood_group', models.CharField(choices=GROUPS, max_length=3)),
                ('component', models.CharField(choices=COMPONENTS, max_length=30)),
                ('units', models.DecimalField(decimal_places=2, max_digits=9)),
                ('reason', models.CharField(blank=True, max_length=250)),
                ('status', models.CharField(choices=STATUSES, default='pending', max_length=12)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('sender', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='outgoing_blood_supplies', to=settings.AUTH_USER_MODEL)),
                ('receiver', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='incoming_blood_supplies', to=settings.AUTH_USER_MODEL)),
            ],
            options={
                'ordering': ['-created_at', '-id'],
                'constraints': [
                    models.CheckConstraint(condition=models.Q(units__gt=0), name='positive_transfer_units'),
                    models.CheckConstraint(condition=~models.Q(sender=models.F('receiver')), name='different_transfer_hospitals'),
                ],
            },
        ),
    ]
