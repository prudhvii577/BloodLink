from decimal import Decimal

from django.core.management import call_command
from django.test import TestCase
from rest_framework.test import APIClient

from .models import BloodStock, BloodTransfer, User


class HospitalExchangeTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.supplier = User.objects.create_user(
            username='Meera', user_type='hospital', hospital_name='Sunrise', city='Hyderabad'
        )
        cls.receiver = User.objects.create_user(
            username='Arjun', user_type='hospital', hospital_name='Lotus', city='Hyderabad'
        )
        cls.other = User.objects.create_user(
            username='Kavya', user_type='hospital', hospital_name='Hope', city='Pune'
        )
        cls.donor = User.objects.create_user(username='Ananya', user_type='donor')
        cls.source = BloodStock.objects.create(
            hospital=cls.supplier, blood_group='B+', component='Whole Blood',
            units_on_hand=Decimal('10.00'),
        )

    def setUp(self):
        self.client = APIClient()

    def login(self, user):
        self.client.force_authenticate(user)

    def make_request(self, units='3.00', user=None, stock=None):
        self.login(user or self.receiver)
        return self.client.post('/api/hospital/transfers/', {
            'stock_id': (stock or self.source).id, 'units': units, 'reason': 'Demo replenishment'
        }, format='json')

    def action(self, transfer, action, user):
        self.login(user)
        return self.client.post(f'/api/hospital/transfers/{transfer}/{action}/', {}, format='json')

    def assert_stock(self, on_hand, reserved):
        self.source.refresh_from_db()
        self.assertEqual(self.source.units_on_hand, Decimal(on_hand))
        self.assertEqual(self.source.units_reserved, Decimal(reserved))
        self.assertEqual(self.source.units_available, Decimal(on_hand) - Decimal(reserved))

    def test_complete_transfer_and_prevent_replay(self):
        result = self.make_request()
        self.assertEqual(result.status_code, 201)
        self.assertEqual(result.data['status'], 'pending')
        pk = result.data['id']
        self.assert_stock('10', '0')
        self.assertEqual(self.action(pk, 'approve', self.receiver).status_code, 403)
        self.assertEqual(self.action(pk, 'approve', self.supplier).data['status'], 'approved')
        self.assert_stock('10', '3')
        self.assertEqual(self.action(pk, 'approve', self.supplier).status_code, 400)
        self.assertEqual(self.action(pk, 'receive', self.receiver).status_code, 400)
        self.assertEqual(self.action(pk, 'dispatch', self.supplier).data['status'], 'dispatched')
        self.assert_stock('7', '0')
        self.assertFalse(BloodStock.objects.filter(hospital=self.receiver).exists())
        self.assertEqual(self.action(pk, 'dispatch', self.supplier).status_code, 400)
        self.assertEqual(self.action(pk, 'receive', self.supplier).status_code, 403)
        self.assertEqual(self.action(pk, 'receive', self.receiver).data['status'], 'completed')
        self.assertEqual(self.action(pk, 'receive', self.receiver).status_code, 400)
        self.assertEqual(BloodStock.objects.get(hospital=self.receiver).units_on_hand, Decimal('3'))
        self.assert_stock('7', '0')

    def test_receive_adds_to_existing_stock(self):
        existing = BloodStock.objects.create(
            hospital=self.receiver, blood_group='B+', component='Whole Blood',
            units_on_hand=Decimal('2.00'),
        )
        pk = self.make_request('1.50').data['id']
        for action, user in [('approve', self.supplier), ('dispatch', self.supplier), ('receive', self.receiver)]:
            self.assertEqual(self.action(pk, action, user).status_code, 200)
        existing.refresh_from_db()
        self.assertEqual(existing.units_on_hand, Decimal('3.50'))
        self.assert_stock('8.50', '0')

    def test_over_reservation_and_cancellation(self):
        first = self.make_request('8').data['id']
        second = self.make_request('5', user=self.other).data['id']
        self.assertEqual(self.action(first, 'approve', self.supplier).status_code, 200)
        self.assertEqual(self.action(second, 'approve', self.supplier).status_code, 400)
        self.assertEqual(BloodTransfer.objects.get(pk=second).status, 'pending')
        self.assert_stock('10', '8')
        self.assertEqual(self.action(first, 'cancel', self.receiver).status_code, 200)
        self.assertEqual(self.action(first, 'cancel', self.receiver).status_code, 400)
        self.assert_stock('10', '0')
        self.assertEqual(self.action(second, 'approve', self.supplier).status_code, 200)
        self.assert_stock('10', '5')

    def test_reject_pending_and_cancel_pending(self):
        first = self.make_request().data['id']
        second = self.make_request().data['id']
        self.assertEqual(self.action(first, 'reject', self.receiver).status_code, 403)
        self.assertEqual(self.action(first, 'reject', self.supplier).data['status'], 'rejected')
        self.assertEqual(self.action(second, 'cancel', self.receiver).data['status'], 'cancelled')
        self.assert_stock('10', '0')

    def test_stock_search_and_ownership(self):
        self.login(self.receiver)
        endpoint = '/api/hospital/stock-search/'
        result = self.client.get(endpoint, {'blood_group': 'B+', 'component': 'Whole Blood', 'city': 'hyder'})
        self.assertEqual([r['id'] for r in result.data], [self.source.id])
        self.assertEqual(self.client.get(endpoint, {'component': 'Plasma'}).data, [])
        self.assertEqual(self.client.get('/api/hospital/inventory/').data, [])
        self.login(self.supplier)
        self.assertEqual(self.client.get(endpoint).data, [])
        self.assertEqual(self.make_request(user=self.supplier).status_code, 400)

    def test_invalid_quantities_and_stock_update(self):
        for quantity in ['0', '-1', '0.25', '10.5', 'abc', '10000000']:
            self.assertEqual(self.make_request(quantity).status_code, 400, quantity)
        pk = self.make_request('3').data['id']
        self.action(pk, 'approve', self.supplier)
        payload = {'blood_group': 'B+', 'component': 'Whole Blood', 'units_on_hand': '2'}
        self.login(self.supplier)
        self.assertEqual(self.client.post('/api/hospital/inventory/', payload, format='json').status_code, 400)
        self.assert_stock('10', '3')
        payload['units_on_hand'] = '4'
        self.assertEqual(self.client.post('/api/hospital/inventory/', payload, format='json').status_code, 200)
        self.assert_stock('4', '3')

    def test_permissions_directions_and_history(self):
        for endpoint in ('inventory/', 'stock-search/', 'transfers/'):
            self.assertEqual(self.client.get('/api/hospital/' + endpoint).status_code, 401)
        self.login(self.donor)
        for endpoint in ('inventory/', 'stock-search/', 'transfers/'):
            self.assertEqual(self.client.get('/api/hospital/' + endpoint).status_code, 403)
        pk = self.make_request().data['id']
        self.login(self.other)
        self.assertEqual(self.client.get('/api/hospital/transfers/').data, [])
        self.assertEqual(self.action(pk, 'approve', self.other).status_code, 404)
        self.login(self.supplier)
        self.assertEqual(len(self.client.get('/api/hospital/transfers/', {'direction': 'incoming'}).data), 1)
        self.assertEqual(self.client.get('/api/hospital/transfers/', {'direction': 'outgoing'}).data, [])
        self.login(self.receiver)
        self.assertEqual(len(self.client.get('/api/hospital/transfers/', {'direction': 'outgoing'}).data), 1)
        self.assertEqual(self.client.get('/api/hospital/transfers/', {'status': 'completed'}).data, [])

    def test_seed_inventory_is_non_destructive(self):
        BloodStock.objects.filter(pk=self.source.pk).update(units_on_hand=4)
        call_command('seed_inventory')
        self.assert_stock('4', '0')
        count = BloodStock.objects.count()
        call_command('seed_inventory')
        self.assertEqual(BloodStock.objects.count(), count)
        self.assert_stock('4', '0')
