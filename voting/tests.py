from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from django.urls import reverse
from .models import Election
from django.utils import timezone

User = get_user_model()

class ElectionSlugTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.superuser = User.objects.create_superuser(
            username='admin',
            email='admin@example.com',
            password='password',
            nin='11111111111',
            state='Lagos'
        )
        self.client.force_login(self.superuser)

    def test_create_duplicate_election_titles(self):
        """Test that creating elections with the same title generates unique slugs."""
        url = reverse('voting:admin_dashboard')
        data = {
            'create_election': '1',
            'title': 'General Election 2025',
            'start_at': timezone.now(),
            'end_at': timezone.now() + timezone.timedelta(days=1)
        }

        # Create first election
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 302) # Should redirect on success
        self.assertEqual(Election.objects.count(), 1)

        # Create second election with same title
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 302) # Should redirect on success
        self.assertEqual(Election.objects.count(), 2)

        elections = Election.objects.all()
        self.assertNotEqual(elections[0].slug, elections[1].slug)
        print(f"Slug 1: {elections[0].slug}")
        print(f"Slug 2: {elections[1].slug}")
