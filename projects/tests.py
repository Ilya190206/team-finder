from django.test import TestCase
from django.urls import reverse
from users.models import User
from .models import Project

class ProjectTestCase(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email='owner@example.com',
            name='Owner',
            surname='User',
            password='password123'
        )
        self.project = Project.objects.create(
            name='Test Project',
            description='Description',
            owner=self.user
        )

    def test_project_creation(self):
        """Тест: создание проекта"""
        self.assertEqual(self.project.name, 'Test Project')
        self.assertEqual(self.project.owner, self.user)
        self.assertEqual(self.project.status, 'open')

    def test_project_list_view(self):
        """Тест: страница списка проектов открывается и содержит проект"""
        response = self.client.get(reverse('projects:project_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Test Project')