from django.core.management.base import BaseCommand
from django.core.management import call_command
from django.db import connection
import os


class Command(BaseCommand):
    help = 'Clear votes while preserving users and election data'

    def handle(self, *args, **options):
        self.stdout.write(self.style.WARNING('Clearing votes...'))
        
        from voting.models import Vote, Ballot
        
        # Delete all votes and ballots to start fresh
        vote_count = Vote.objects.count()
        ballot_count = Ballot.objects.count()
        
        Vote.objects.all().delete()
        Ballot.objects.all().delete()
        
        self.stdout.write(self.style.SUCCESS(f'✓ Deleted {vote_count} votes'))
        self.stdout.write(self.style.SUCCESS(f'✓ Deleted {ballot_count} ballots'))
        
        self.stdout.write(self.style.SUCCESS('\n✅ Votes cleared! Users and election data preserved.'))
        self.stdout.write('\nUsers can now vote again:')
        
        from voting.models import Voter
        for voter in Voter.objects.exclude(username='admin'):
            self.stdout.write(f'  - {voter.username}')

