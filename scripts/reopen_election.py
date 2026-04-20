import os
import sys
import django
from django.utils import timezone
from datetime import timedelta

# Add the project root to the python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "evote.settings")
django.setup()

from voting.models import Election

def reopen_election():
    # Get the most recent election (or all closed ones?)
    # Let's target the latest one based on start_at
    election = Election.objects.order_by('-start_at').first()
    
    if not election:
        print("No elections found.")
        return

    print(f"Found election: {election.title}")
    print(f"Current status: {'Open' if election.is_open() else 'Closed'}")
    print(f"Ends at: {election.end_at}")

    # Extend by 24 hours from NOW (to ensure it opens)
    new_end = timezone.now() + timedelta(hours=24)
    election.end_at = new_end
    election.is_published = True # Ensure it's published
    election.save()
    
    print(f"Election reopened! New end time: {election.end_at}")

if __name__ == "__main__":
    reopen_election()
