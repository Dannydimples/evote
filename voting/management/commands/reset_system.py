from django.core.management.base import BaseCommand
from voting.models import Vote, Ballot, Candidate, Position, Election, Voter
from django.contrib.auth import get_user_model

class Command(BaseCommand):
    help = 'Resets the voting system by clearing all data except superusers.'

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.WARNING('Resetting system data...'))

        # Delete all votes
        Vote.objects.all().delete()
        self.stdout.write('Votes cleared.')

        # Delete all ballots
        Ballot.objects.all().delete()
        self.stdout.write('Ballots cleared.')

        # Delete all candidates
        Candidate.objects.all().delete()
        self.stdout.write('Candidates cleared.')

        # Delete all positions
        Position.objects.all().delete()
        self.stdout.write('Positions cleared.')

        # Delete all elections
        Election.objects.all().delete()
        self.stdout.write('Elections cleared.')

        # Delete all non-superuser voters
        User = get_user_model()
        count, _ = User.objects.filter(is_superuser=False).delete()
        self.stdout.write(f'{count} Voters cleared.')

        self.stdout.write(self.style.SUCCESS('System reset complete! All data (except superusers) has been wiped.'))
