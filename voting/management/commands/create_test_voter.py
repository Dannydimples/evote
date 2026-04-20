from django.core.management.base import BaseCommand
from voting.models import Voter


class Command(BaseCommand):
    help = 'Create a test voter account for testing'

    def handle(self, *args, **options):
        # Check if test voter already exists
        if Voter.objects.filter(username='testvoter').exists():
            self.stdout.write(self.style.WARNING('Test voter already exists!'))
            self.stdout.write('\nLogin credentials:')
            self.stdout.write('Username: testvoter')
            self.stdout.write('Password: testvoter123')
            return

        # Create test voter
        voter = Voter.objects.create_user(
            username='testvoter',
            email='testvoter@evote.local',
            password='testvoter123',
            nin='12345678901',
            state='Lagos',
            verified=True
        )

        self.stdout.write(self.style.SUCCESS('✓ Test voter created successfully!'))
        self.stdout.write('\n' + '='*60)
        self.stdout.write('TEST VOTER ACCOUNT')
        self.stdout.write('='*60)
        self.stdout.write(f'Username: {voter.username}')
        self.stdout.write(f'Email: {voter.email}')
        self.stdout.write(f'State: {voter.state}')
        self.stdout.write(f'NIN: {voter.nin}')
        self.stdout.write(f'Verified: {voter.verified}')
        self.stdout.write('\nLogin Password: testvoter123')
        self.stdout.write('\n' + self.style.SUCCESS('✓ Ready to test voting!'))
