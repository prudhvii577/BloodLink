from datetime import timedelta
from django.core.management import call_command
from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient
from .models import User, BloodRequest, Pledge, GIVES_TO

class BloodLinkTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        call_command('seed_requests')

    def setUp(self):
        self.client = APIClient()

    def login(self, name):
        self.client.force_authenticate(User.objects.get(username=name))

    def test_public_filters(self):
        self.assertEqual(self.client.get('/api/requests/').data['count'], 48)
        self.assertEqual(len(self.client.get('/api/requests/').data['results']), 5)
        self.assertEqual(self.client.get('/api/requests/?component=Platelets').data['count'], 0)
        self.assertIn('Platelets', self.client.get('/api/components/').data)
        self.assertGreater(self.client.get('/api/requests/', {'blood_group': 'O+'}).data['count'], 0)
        self.assertEqual(self.client.get('/api/requests/?nonsense=xyz').data['count'], 48)
        self.assertNotIn('can_give', self.client.get('/api/requests/7/').data)

    def test_tiers_and_compatibility(self):
        self.assertEqual(self.client.get('/api/requests/?is_critical=true').status_code, 401)
        self.assertEqual(self.client.get('/api/requests/22/').status_code, 404)
        self.login('Rahul')
        self.assertEqual(self.client.get('/api/requests/?is_critical=true').status_code, 403)
        self.assertEqual(self.client.get('/api/requests/?compatible=true').data['count'], 14)
        self.assertEqual(self.client.get('/api/requests/22/').status_code, 404)
        self.login('Ananya')
        self.assertEqual(self.client.get('/api/requests/?compatible=true').data['count'], 54)
        critical = self.client.get('/api/requests/?is_critical=true&page_size=6').data
        self.assertEqual(critical['count'], 6)
        self.assertEqual(len(critical['results']), 6)
        self.assertTrue(critical['results'][0]['contact_phone'])

    def test_eligibility_boundaries_and_preview(self):
        u = User.objects.get(username='Rahul')
        today = timezone.localdate()
        original = u.last_donation
        for days, expected in [(89, False), (90, True), (91, True)]:
            u.last_donation = today - timedelta(days=days)
            self.assertEqual(u.is_eligible, expected)
        u.last_donation = None
        self.assertTrue(u.is_eligible)
        self.login('Meera')
        current = self.client.get('/api/hospital/requests/7/donors/').data
        self.assertEqual({x['username'] for x in current}, {'Ananya', 'Aditi', 'Vikram', 'Isha'})
        future = self.client.get('/api/hospital/requests/7/donors/', {'on': (today + timedelta(days=60)).isoformat()}).data
        self.assertIn('Rahul', [x['username'] for x in future])
        u.refresh_from_db()
        self.assertEqual(u.last_donation, original)

    def test_pledge_withdraw_donation_and_access(self):
        self.login('Rahul')
        self.assertEqual(self.client.post('/api/pledges/', {'request': 7}).status_code, 403)
        self.login('Ananya')
        r = self.client.post('/api/pledges/', {'request': 7})
        self.assertEqual(r.status_code, 201)
        pid = r.data['id']
        first = BloodRequest.objects.get(pk=7).first_accepted_at
        self.assertEqual(self.client.post('/api/pledges/', {'request': 7}).status_code, 409)
        self.login('Rahul')
        self.assertEqual(self.client.get(f'/api/pledges/{pid}/').status_code, 404)
        self.login('Ananya')
        self.assertEqual(self.client.post(f'/api/pledges/{pid}/withdraw/').status_code, 200)
        req = BloodRequest.objects.get(pk=7)
        self.assertEqual(req.status, 'open')
        self.assertEqual(req.first_accepted_at, first)
        self.login('Aditi')
        p = self.client.post('/api/pledges/', {'request': 7})
        self.assertEqual(p.status_code, 201)
        pid = p.data['id']
        self.login('Arjun')
        self.assertEqual(self.client.get('/api/hospital/requests/7/donors/').status_code, 404)
        self.assertEqual(self.client.post(f'/api/hospital/pledges/{pid}/donate/').status_code, 404)
        self.login('Meera')
        self.assertEqual(self.client.post('/api/hospital/requests/7/expire/').status_code, 400)
        self.assertEqual(self.client.post(f'/api/hospital/pledges/{pid}/donate/').status_code, 200)
        self.assertEqual(Pledge.objects.get(pk=pid).status, 'donated')
        self.assertEqual(BloodRequest.objects.get(pk=7).status, 'donated')
        self.assertEqual(User.objects.get(username='Aditi').last_donation, timezone.localdate())
        self.assertEqual(self.client.post('/api/hospital/requests/7/close/').status_code, 200)
        self.login('Aditi')
        self.assertEqual(self.client.get('/api/requests/?is_critical=true').status_code, 403)
        self.assertEqual(len(self.client.get('/api/pledges/?status=donated').data), 1)

    def test_registration_and_empty_dashboard(self):
        body = {'username': 'newhospital', 'password': 'password123', 'user_type': 'hospital', 'city': 'Pune', 'hospital_name': 'Demo Hospital'}
        r = self.client.post('/api/users/register/', body, format='json')
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.data, {'message': 'Account created!'})
        self.login('newhospital')
        d = self.client.get('/api/hospital/dashboard/').data
        self.assertEqual(d['avg_hours_to_first_acceptance'], '0.00')
        self.assertEqual(len(d['daily_activity']), 7)
        body = {'title': 'New request', 'city': 'Pune', 'blood_group': 'A+', 'component': 'Whole Blood', 'urgency': 'routine', 'units_needed': '0', 'needed_by': timezone.localdate().isoformat()}
        self.assertEqual(self.client.post('/api/hospital/requests/', body, format='json').status_code, 400)
        body['units_needed'] = '0.50'
        r = self.client.post('/api/hospital/requests/', body, format='json')
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.data['units_needed'], '0.50')
        self.assertIn('image_url', self.client.get('/api/hospital/requests/').data[0])

    def test_compatibility_table(self):
        d = self.client.get('/api/compatibility/').data
        self.assertEqual(len(d['gives_to']['O-']), 8)
        self.assertEqual(len(d['receives_from']['AB+']), 8)
        self.assertEqual(d['receives_from']['B+'], [x for x in GIVES_TO if 'B+' in GIVES_TO[x]])
