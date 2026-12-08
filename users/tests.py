from django.test import TestCase, Client
from django.urls import reverse
from .models import User

class UserTestCase(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            email='testuser@example.com',
            name='Test',
            surname='User',
            password='testpassword123'
        )

    def test_user_creation(self):
        """Тест: создание пользователя и генерация аватарки"""
        self.assertEqual(self.user.email, 'testuser@example.com')
        self.assertTrue(self.user.avatar) # Проверяем, что аватарка сгенерировалась

    def test_login(self):
        """Тест: авторизация по email и паролю"""
        login_successful = self.client.login(email='testuser@example.com', password='testpassword123')
        self.assertTrue(login_successful)