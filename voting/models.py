from django.contrib.auth.models import AbstractUser
from django.conf import settings
from django.db import models
from django.db.models import Count, F
from django.utils import timezone
import uuid


# Nigerian States
NIGERIAN_STATES = [
    ("Abia", "Abia"),
    ("Adamawa", "Adamawa"),
    ("Akwa Ibom", "Akwa Ibom"),
    ("Anambra", "Anambra"),
    ("Bauchi", "Bauchi"),
    ("Bayelsa", "Bayelsa"),
    ("Benue", "Benue"),
    ("Borno", "Borno"),
    ("Cross River", "Cross River"),
    ("Delta", "Delta"),
    ("Ebonyi", "Ebonyi"),
    ("Edo", "Edo"),
    ("Ekiti", "Ekiti"),
    ("Enugu", "Enugu"),
    ("FCT", "FCT"),
    ("Gombe", "Gombe"),
    ("Imo", "Imo"),
    ("Jigawa", "Jigawa"),
    ("Kaduna", "Kaduna"),
    ("Kano", "Kano"),
    ("Katsina", "Katsina"),
    ("Kebbi", "Kebbi"),
    ("Kogi", "Kogi"),
    ("Kwara", "Kwara"),
    ("Lagos", "Lagos"),
    ("Nasarawa", "Nasarawa"),
    ("Niger", "Niger"),
    ("Ogun", "Ogun"),
    ("Ondo", "Ondo"),
    ("Osun", "Osun"),
    ("Oyo", "Oyo"),
    ("Plateau", "Plateau"),
    ("Rivers", "Rivers"),
    ("Sokoto", "Sokoto"),
    ("Taraba", "Taraba"),
    ("Yobe", "Yobe"),
    ("Zamfara", "Zamfara"),
]


class Voter(AbstractUser):
    """Custom user model for voters with NIN and state information."""
    nin = models.CharField(max_length=11, unique=True)
    state = models.CharField(max_length=20, choices=NIGERIAN_STATES)
    verified = models.BooleanField(default=False)
    
    def __str__(self):
        return f"{self.username} ({self.state})"


class State(models.Model):
    """Nigerian states for mapping."""
    name = models.CharField(max_length=100, unique=True)
    code = models.CharField(max_length=10, unique=True)  # e.g. "LA" for Lagos

    def __str__(self):
        return self.name


class Election(models.Model):
    """Election model."""
    title = models.CharField(max_length=255)
    slug = models.SlugField(unique=True)
    start_at = models.DateTimeField()
    end_at = models.DateTimeField()
    is_published = models.BooleanField(default=False)

    def is_open(self):
        now = timezone.now()
        return self.is_published and self.start_at <= now < self.end_at

    def __str__(self):
        return self.title


class Position(models.Model):
    """Position/role to vote for in an election."""
    election = models.ForeignKey(Election, related_name="positions", on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    max_choices = models.PositiveSmallIntegerField(default=1)

    def __str__(self):
        return f"{self.title} ({self.election.title})"


class Candidate(models.Model):
    """Candidate for a position."""
    position = models.ForeignKey(Position, related_name="candidates", on_delete=models.CASCADE)
    name = models.CharField(max_length=200)
    state = models.ForeignKey(State, null=True, blank=True, on_delete=models.SET_NULL)

    def __str__(self):
        return f"{self.name} ({self.position.title})"


class Ballot(models.Model):
    """Ballot submitted by a voter for an election."""
    voter = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    election = models.ForeignKey(Election, on_delete=models.CASCADE)
    submitted_at = models.DateTimeField(auto_now_add=True)
    receipt = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)

    class Meta:
        unique_together = ("voter", "election")

    def __str__(self):
        return f"{self.voter.username} - {self.election.title}"


class Vote(models.Model):
    """Individual vote on a ballot."""
    ballot = models.ForeignKey(Ballot, related_name='votes', on_delete=models.CASCADE)
    position = models.ForeignKey(Position, on_delete=models.PROTECT)
    candidate = models.ForeignKey(Candidate, null=True, blank=True, on_delete=models.PROTECT)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("ballot", "position", "candidate")

    def __str__(self):
        return f"{self.ballot.voter.username} - {self.position.title}"


def leader_per_state(election):
    """Returns dict of leading candidate per state for a given election."""
    qs = Vote.objects.filter(
        ballot__election=election,
        candidate__isnull=False
    ).select_related("candidate", "ballot__voter")
    
    counts = qs.values(
        'ballot__voter__state',
        'candidate__id',
        'candidate__name'
    ).annotate(
        votes=Count('id')
    ).order_by('ballot__voter__state', '-votes')
    
    leaders = {}
    for row in counts:
        state = row['ballot__voter__state'] or 'UNKNOWN'
        if state not in leaders:
            leaders[state] = {
                "candidate_id": row['candidate__id'],
                "candidate_name": row['candidate__name'],
                "votes": row['votes']
            }
    return leaders





class SystemSettings(models.Model):
    """Singleton model for system-wide settings."""
    site_title = models.CharField(max_length=200, default="E-Voting System")
    allow_registration = models.BooleanField(default=True, help_text="Uncheck to disable new voter registration.")
    show_results_publicly = models.BooleanField(default=False, help_text="Check to allow public viewing of results.")
    
    def save(self, *args, **kwargs):
        if not self.pk and SystemSettings.objects.exists():
            # If you're trying to save a new instance but one exists, update the existing one
            return SystemSettings.objects.first().save(*args, **kwargs)
        return super(SystemSettings, self).save(*args, **kwargs)

    @classmethod
    def load(cls):
        obj, created = cls.objects.get_or_create(pk=1)
        return obj

    def __str__(self):
        return "System Settings"

    class Meta:
        verbose_name_plural = "System Settings"
