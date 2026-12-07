from datetime import timedelta
from decimal import Decimal
from django.core.management import call_command
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone
from core.models import User, BloodRequest, Pledge, GIVES_TO

class Command(BaseCommand):
    help = 'Reset and populate the local demonstration database (destructive).'

    @transaction.atomic
    def handle(self, *args, **options):
        Pledge.objects.all().delete()
        BloodRequest.objects.all().delete()
        User.objects.filter(is_superuser=False).delete()
        today = timezone.localdate()
        now = timezone.now()
        hospitals = []
        for name, hospital, city in [('Meera', 'Sunrise General Hospital', 'Hyderabad'), ('Arjun', 'Lotus Medical Centre', 'Hyderabad'), ('Kavya', 'Hope Hospital', 'Pune'), ('Nikhil', 'City Care Hospital', 'Mumbai'), ('Diya', 'Green Valley Hospital', 'Bengaluru')]:
            hospitals.append(User.objects.create_user(username=name, password='secret123', user_type='hospital', hospital_name=hospital, city=city))
        entries = [('Ananya', 'O-', 'Hyderabad', 120), ('Rahul', 'B+', 'Hyderabad', 30), ('Aditi', 'O+', 'Hyderabad', None), ('Vikram', 'B-', 'Hyderabad', None), ('Isha', 'B+', 'Hyderabad', 100), ('Rohan', 'A+', 'Pune', None), ('Neha', 'AB+', 'Mumbai', None), ('Dev', 'A-', 'Bengaluru', 150), ('Sara', 'AB-', 'Pune', 95), ('Aman', 'O+', 'Mumbai', 20), ('Priya', 'A+', 'Bengaluru', 45), ('Kiran', 'B-', 'Pune', 60)]
        donors = []
        for i, (name, g, city, days) in enumerate(entries):
            donors.append(User.objects.create_user(username=name, password='secret123', first_name=name, user_type='donor', blood_group=g, city=city, last_donation=today - timedelta(days=days) if days is not None else None, email=f'{name.lower()}@example.invalid', phone=f'00000000{i:02}'))
        critical = {3, 14, 22, 29, 38, 50}
        b_groups = {2, 5, 7, 9, 11, 15, 18, 21, 25, 30, 34, 40, 45, 52}
        half = {3, 14, 27, 38, 50}
        components = ['Whole Blood'] * 16 + ['Packed Red Cells'] * 15 + ['Plasma'] * 12 + ['Cryoprecipitate'] * 11
        titles = ['Blood support for scheduled surgery', 'Blood required for trauma care', 'Neonatal transfusion support', 'Blood support for anaemia treatment', 'Blood needed for emergency surgery', 'Blood support for ongoing treatment']
        rows = []
        for i in range(1, 55):
            h = hospitals[0] if i <= 14 else hospitals[1 + (i - 15) % 4]
            g = ('B+' if i % 2 else 'AB+') if i in b_groups else ['O-', 'O+', 'A-', 'A+', 'B-', 'AB-'][i % 6]
            if i == 7:
                g = 'B+'
            if i == 22:
                g = 'O-'
            obj = BloodRequest.objects.create(id=i, title='Whole blood for knee replacement surgery' if i == 7 else titles[(i - 1) % len(titles)], hospital=h, hospital_name=h.hospital_name, city=h.city, blood_group=g, component=components[i - 1], urgency='emergency' if i in critical else ['routine', 'urgent', 'emergency'][i % 3], units_needed=Decimal('.50') if i in half else Decimal('2.00') if i == 7 else Decimal(1 + i % 4), needed_by=today + timedelta(days=2 + i % 18), imageUrl='http://localhost:8000/static/bloodlink/request.svg', is_critical=i in critical, contact_name=f'Dr. {h.username}' if i in critical else '', contact_phone='0000000000' if i in critical else '', ward='Blood bank desk' if i in critical else '')
            posted = now - timedelta(days=i % 30, hours=2)
            BloodRequest.objects.filter(pk=i).update(created_at=posted)
            obj.created_at = posted
            rows.append(obj)
        count = 0
        for obj in rows:
            if count >= 40:
                break
            if obj.id == 7 or obj.is_critical:
                continue
            for d in donors[2:]:
                if obj.blood_group not in GIVES_TO[d.blood_group]:
                    continue
                donated = bool(d.last_donation and (today - d.last_donation).days < 90 and (count % 3 == 0))
                p = Pledge.objects.create(request=obj, donor=d, blood_group=d.blood_group, request_title=obj.title, hospital_name=obj.hospital_name, status='donated' if donated else 'pledged', donated_at=now - timedelta(days=1) if donated else None)
                Pledge.objects.filter(pk=p.pk).update(created_at=obj.created_at + timedelta(hours=1))
                obj.status = 'donated' if donated else 'accepted'
                obj.first_accepted_at = obj.created_at + timedelta(hours=1)
                obj.save(update_fields=['status', 'first_accepted_at'])
                count += 1
                break
        self.stdout.write(self.style.SUCCESS(f'Created 54 requests, 12 donors, 5 hospitals and {count} sample pledges.'))
        call_command('seed_inventory')
