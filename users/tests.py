from django.test import TestCase
from django.urls import reverse

from .models import User


class RegistrationTests(TestCase):
    def test_registration_requires_phone_and_creates_avatar(self):
        response = self.client.post(reverse('users:register'), {
            'name': 'Иван', 'surname': 'Иванов', 'email': 'ivan@example.com',
            'phone': '+79991234567', 'password': 'StrongPass123!'
        })
        self.assertEqual(response.status_code, 302)
        user = User.objects.get(email='ivan@example.com')
        self.assertTrue(user.avatar)
        self.assertTrue(user.check_password('StrongPass123!'))

    def test_registration_rejects_duplicate_normalized_phone(self):
        User.objects.create_user(email='a@example.com', 
                                 name='A', 
                                 surname='A', 
                                 phone='89991234567', 
                                 password='x')
        response = self.client.post(reverse('users:register'), {
            'name': 'B', 'surname': 'B', 'email': 'b@example.com',
            'phone': '+79991234567', 'password': 'x'
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(User.objects.count(), 1)
