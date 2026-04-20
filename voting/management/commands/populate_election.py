from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from voting.models import Election, Position, Candidate, State


class Command(BaseCommand):
    help = 'Populate election data with positions and candidates'

    def handle(self, *args, **options):
        # Check if election already exists
        if Election.objects.filter(slug='presidential-2025').exists():
            self.stdout.write(self.style.WARNING('Election "presidential-2025" already exists. Skipping...'))
            return

        # Create Election
        now = timezone.now()
        election = Election.objects.create(
            title='Presidential Election 2025',
            slug='presidential-2025',
            start_at=now + timedelta(hours=1),  # Starts in 1 hour
            end_at=now + timedelta(days=1),    # Ends in 1 day
            is_published=True
        )
        self.stdout.write(self.style.SUCCESS(f'✓ Created election: {election.title}'))

        # Create Positions
        positions_data = [
            ('President', 1),
            ('Vice President', 1),
            ('Senate', 3),  # Multiple choices
        ]
        
        positions = {}
        for pos_title, max_choices in positions_data:
            pos = Position.objects.create(
                election=election,
                title=pos_title,
                max_choices=max_choices
            )
            positions[pos_title] = pos
            self.stdout.write(f'  ✓ Created position: {pos_title}')

        # Get some states for candidate home states
        states = list(State.objects.all()[:5])  # Get first 5 states

        # Create Candidates for President (1 choice only)
        presidential_candidates = [
            {'name': 'Bola Ahmed Tinubu', 'state': 0},
            {'name': 'Atiku Abubakar', 'state': 1},
            {'name': 'Peter Obi', 'state': 2},
            {'name': 'Rabiu Kwankwaso', 'state': 3},
        ]
        
        for candidate_data in presidential_candidates:
            Candidate.objects.create(
                position=positions['President'],
                name=candidate_data['name'],
                state=states[candidate_data['state']] if candidate_data['state'] < len(states) else None
            )
            self.stdout.write(f'    ✓ Created candidate: {candidate_data["name"]} (President)')

        # Create Candidates for Vice President
        vp_candidates = [
            {'name': 'Kashim Shettima', 'state': 1},
            {'name': 'Yusuf Datti Baba-Ahmed', 'state': 2},
            {'name': 'Jerry Useni', 'state': 3},
            {'name': 'Isaac Kipchoge', 'state': 0},
        ]
        
        for candidate_data in vp_candidates:
            Candidate.objects.create(
                position=positions['Vice President'],
                name=candidate_data['name'],
                state=states[candidate_data['state']] if candidate_data['state'] < len(states) else None
            )
            self.stdout.write(f'    ✓ Created candidate: {candidate_data["name"]} (Vice President)')

        # Create Candidates for Senate (multiple from different states)
        senate_candidates = [
            {'name': 'Toyin Saraki', 'state': 0},
            {'name': 'Esther Nenadi Usman', 'state': 1},
            {'name': 'Ahmed Lawan', 'state': 2},
            {'name': 'Godswill Akpabio', 'state': 3},
            {'name': 'Stella Oduagwu', 'state': 4},
            {'name': 'Orji Uzor Kalu', 'state': 0},
            {'name': 'Abdulfatai Ahmed', 'state': 1},
            {'name': 'Suleiman Hunkuyi', 'state': 2},
            {'name': 'Nkechi Nwabueze', 'state': 3},
            {'name': 'Rose Oche', 'state': 4},
        ]
        
        for candidate_data in senate_candidates:
            Candidate.objects.create(
                position=positions['Senate'],
                name=candidate_data['name'],
                state=states[candidate_data['state']] if candidate_data['state'] < len(states) else None
            )
            self.stdout.write(f'    ✓ Created candidate: {candidate_data["name"]} (Senate)')

        self.stdout.write(self.style.SUCCESS('\n' + '='*60))
        self.stdout.write(self.style.SUCCESS('Election Setup Complete!'))
        self.stdout.write(self.style.SUCCESS('='*60))
        self.stdout.write(f'\nElection: {election.title}')
        self.stdout.write(f'Slug: {election.slug}')
        self.stdout.write(f'Published: {election.is_published}')
        self.stdout.write(f'Voting Period: {election.start_at} to {election.end_at}')
        self.stdout.write(f'\nPositions: {len(positions)}')
        
        total_candidates = Candidate.objects.filter(position__election=election).count()
        self.stdout.write(f'Total Candidates: {total_candidates}')
        
        self.stdout.write('\n' + self.style.SUCCESS('✓ Election is ready for voting!'))
        self.stdout.write(self.style.SUCCESS('✓ Visit http://localhost:8000/ to start voting'))
