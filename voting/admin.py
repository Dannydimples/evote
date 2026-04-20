from django.contrib import admin, messages
from django.utils import timezone
from datetime import timedelta
from .models import Voter, State, Election, Position, Candidate, Ballot, Vote, SystemSettings

admin.site.register(SystemSettings)

@admin.register(Voter)
class VoterAdmin(admin.ModelAdmin):
    list_display = ('username', 'email', 'state', 'verified')
    list_filter = ('state', 'verified', 'date_joined')
    search_fields = ('username', 'email', 'nin')


@admin.register(State)
class StateAdmin(admin.ModelAdmin):
    list_display = ('name', 'code')
    search_fields = ('name', 'code')


@admin.register(Election)
class ElectionAdmin(admin.ModelAdmin):
    list_display = ('title', 'slug', 'start_at', 'end_at', 'is_published', 'is_open_status')
    list_filter = ('is_published', 'start_at', 'end_at')
    prepopulated_fields = {'slug': ('title',)}
    actions = ('open_voting_now', 'close_voting_now')
    fields = ('title', 'slug', 'start_at', 'end_at', 'is_published')

    def is_open_status(self, obj):
        try:
            return obj.is_open()
        except Exception:
            return False
    is_open_status.boolean = True
    is_open_status.short_description = 'Open?'

    def open_voting_now(self, request, queryset):
        """Admin action: set selected elections to open now (start = now-1m, end = now+1d)."""
        now = timezone.now()
        for election in queryset:
            election.start_at = now - timedelta(minutes=1)
            election.end_at = now + timedelta(days=1)
            election.is_published = True
            election.save()
        self.message_user(request, f"Updated {queryset.count()} election(s) to be OPEN now.", level=messages.SUCCESS)
    open_voting_now.short_description = 'Open voting now (set start/end around now)'

    def close_voting_now(self, request, queryset):
        """Admin action: close selected elections immediately (end = now - 1s)."""
        now = timezone.now()
        for election in queryset:
            election.end_at = now - timedelta(seconds=1)
            election.save()
        self.message_user(request, f"Closed {queryset.count()} election(s) immediately.", level=messages.SUCCESS)
    close_voting_now.short_description = 'Close voting now (end immediately)'


@admin.register(Position)
class PositionAdmin(admin.ModelAdmin):
    list_display = ('title', 'election', 'max_choices')
    list_filter = ('election',)


@admin.register(Candidate)
class CandidateAdmin(admin.ModelAdmin):
    list_display = ('name', 'position', 'state')
    list_filter = ('state', 'position__election')
    search_fields = ('name',)


@admin.register(Ballot)
class BallotAdmin(admin.ModelAdmin):
    list_display = ('voter', 'election', 'submitted_at', 'receipt')
    list_filter = ('election', 'submitted_at')
    search_fields = ('voter__username', 'receipt')
    readonly_fields = ('receipt', 'submitted_at')


@admin.register(Vote)
class VoteAdmin(admin.ModelAdmin):
    list_display = ('ballot', 'position', 'candidate', 'created_at')
    list_filter = ('ballot__election', 'position', 'created_at')
    readonly_fields = ('created_at',)