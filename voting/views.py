from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db import transaction, IntegrityError
from django.http import JsonResponse, HttpResponse
import csv
import io
from django.db.models import Count
from django.views.decorators.http import require_http_methods
from django.contrib import messages
from django.utils import timezone
from datetime import timedelta
from django.utils.text import slugify
import json
import uuid

from .models import Voter, State, Election, Ballot, Vote, Candidate, Position, SystemSettings
from .forms import ElectionForm, CandidateForm


def home(request):
    """Home page listing all elections."""
    elections = Election.objects.all()
    settings = SystemSettings.load()
    
    # Annotate each election with stats
    for election in elections:
        # Total candidates (Presidential only as per request)
        election.total_candidates = Candidate.objects.filter(
            position__election=election,
            position__title__icontains="President"
        ).count()
        
        # Total votes cast
        election.total_votes = Vote.objects.filter(
            ballot__election=election
        ).count()
        
        # Total voters who voted
        election.total_voters_voted = Ballot.objects.filter(
            election=election
        ).values('voter').distinct().count()
        
        # Calculate voter participation (if we can)
        election.positions_count = election.positions.filter(title__icontains="President").count()
    
    # Add system-wide stats
    total_votes_system = Vote.objects.count()
    total_voters_system = Voter.objects.count()
    
    context = {
        "elections": elections,
        "total_votes_system": total_votes_system,
        "total_voters_system": total_voters_system,
        "settings": settings,
    }
    return render(request, "voting/home.html", context)


@require_http_methods(["GET", "POST"])
def register(request):
    """Register a new voter."""
    settings = SystemSettings.load()
    if not settings.allow_registration:
        messages.error(request, "Registration is currently disabled by the administrator.")
        return redirect('voting:login')

    if request.user.is_authenticated:
        return redirect('voting:home')
    
    if request.method == "POST":
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '').strip()
        password_confirm = request.POST.get('password_confirm', '').strip()
        nin = request.POST.get('nin', '').strip()
        state = request.POST.get('state', '').strip()
        
        # Validation
        if not all([username, email, password, nin, state]):
            messages.error(request, "All fields are required")
            return render(request, "voting/register.html", {"states": State.objects.all()})
        
        if password != password_confirm:
            messages.error(request, "Passwords do not match")
            return render(request, "voting/register.html", {"states": State.objects.all()})
        
        if len(password) < 8:
            messages.error(request, "Password must be at least 8 characters")
            return render(request, "voting/register.html", {"states": State.objects.all()})
        
        if Voter.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return render(request, "voting/register.html", {"states": State.objects.all()})
        
        if Voter.objects.filter(nin=nin).exists():
            messages.error(request, "NIN already registered")
            return render(request, "voting/register.html", {"states": State.objects.all()})
        
        try:
            # Verify NIN
            if verify_nin(nin):
                user = Voter.objects.create_user(
                    username=username,
                    email=email,
                    password=password,
                    nin=nin,
                    state=state,
                    verified=True
                )
                messages.success(request, "Registration successful! Please log in.")
                return redirect('voting:login')
            else:
                messages.error(request, "NIN verification failed. Please check your NIN.")
                return render(request, "voting/register.html", {"states": State.objects.all()})
        except Exception as e:
            messages.error(request, f"Registration error: {str(e)}")
            return render(request, "voting/register.html", {"states": State.objects.all()})
    
    return render(request, "voting/register.html", {"states": State.objects.all()})


@require_http_methods(["GET", "POST"])
def login_view(request):
    """Login a voter."""
    if request.user.is_authenticated:
        return redirect('voting:home')
    
    if request.method == "POST":
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '').strip()
        
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            next_url = request.GET.get('next', 'voting:home')
            return redirect(next_url)
        else:
            messages.error(request, "Invalid username or password")
    
    return render(request, "voting/login.html")


@login_required
def logout_view(request):
    """Logout a voter."""
    logout(request)
    messages.success(request, "You have been logged out.")
    return redirect('voting:home')


def verify_nin(nin: str) -> bool:
    """Verify NIN with external API or return True for testing."""
    # For testing, accept any 11-digit NIN
    if nin.isdigit() and len(nin) == 11:
        return True
    return False


@login_required
def positions_list(request, slug):
    """Display all positions for an election, with voting progress."""
    election = get_object_or_404(Election, slug=slug)
    
    if not election.is_open():
        return render(request, "voting/closed.html", {"election": election})
    
    # Check if user already completed voting
    ballot = Ballot.objects.filter(voter=request.user, election=election).first()
    if ballot:
        # Check if they've voted on all positions
        total_positions = election.positions.count()
        total_votes = ballot.votes.count()
        if total_votes > 0:
            # User has already voted, show already voted page
            return render(request, "voting/already_voted.html", {"election": election})
    
    positions = election.positions.filter(title__icontains="President")
    
    return render(request, "voting/positions_list.html", {
        "election": election,
        "positions": positions,
    })


@login_required
def vote_for_position(request, slug, position_id):
    """Vote for a single position."""
    election = get_object_or_404(Election, slug=slug)
    position = get_object_or_404(Position, id=position_id, election=election)
    
    if not election.is_open():
        return render(request, "voting/closed.html", {"election": election})
    
    if request.method == "POST":
        try:
            with transaction.atomic():
                # Get or create ballot
                ballot, created = Ballot.objects.get_or_create(
                    voter=request.user,
                    election=election
                )
                
                selected = request.POST.getlist(f"position_{position.id}")
                
                # Check max choices
                if len(selected) > position.max_choices:
                    messages.error(request, f"Too many choices for {position.title}")
                    return redirect('voting:vote_for_position', slug=slug, position_id=position_id)
                
                # Delete any existing votes for this position (in case user goes back)
                Vote.objects.filter(ballot=ballot, position=position).delete()
                
                # Create new votes
                votes = []
                if selected:
                    for cid in selected:
                        try:
                            candidate = Candidate.objects.get(pk=cid, position=position)
                            votes.append(Vote(ballot=ballot, position=position, candidate=candidate))
                        except Candidate.DoesNotExist:
                            raise ValueError(f"Invalid candidate selected")
                
                # Only create votes if there were selections (abstention is allowed)
                if votes:
                    Vote.objects.bulk_create(votes)
                
                # Check if this is the last position
                positions = election.positions.filter(title__icontains="President").order_by('id')
                current_index = list(positions.values_list('id', flat=True)).index(position.id)
                
                if current_index < positions.count() - 1:
                    # Go to next position
                    next_position = positions[current_index + 1]
                    return redirect('voting:vote_for_position', slug=slug, position_id=next_position.id)
                else:
                    # All positions done, go to thank you
                    return redirect('voting:thank_you', receipt=ballot.receipt)
        
        except IntegrityError:
            return render(request, "voting/already_voted.html", {"election": election})
        except Exception as e:
            return render(request, "voting/error.html", {"message": str(e)})
    
    # GET request - show voting form for this position
    candidates = position.candidates.all()
    positions = election.positions.filter(title__icontains="President").order_by('id')
    current_index = list(positions.values_list('id', flat=True)).index(position.id)
    total_positions = positions.count()
    
    return render(request, "voting/vote_for_position.html", {
        "election": election,
        "position": position,
        "candidates": candidates,
        "current_step": current_index + 1,
        "total_steps": total_positions,
    })


@login_required
def vote_page(request, slug):
    """Display voting form for an election."""
    election = get_object_or_404(Election, slug=slug)
    
    if not election.is_open():
        return render(request, "voting/closed.html", {"election": election})
    
    # Check if user already voted
    if Ballot.objects.filter(voter=request.user, election=election).exists():
        return render(request, "voting/already_voted.html", {"election": election})
    
    positions = election.positions.filter(title__icontains="President").prefetch_related("candidates")
    
    if request.method == "POST":
        try:
            with transaction.atomic():
                ballot = Ballot.objects.create(voter=request.user, election=election)
                votes = []
                
                for pos in positions:
                    key = f"position_{pos.id}"
                    selected = request.POST.getlist(key)
                    
                    if len(selected) > pos.max_choices:
                        raise ValueError(f"Too many choices for {pos.title}")
                    
                    if not selected:
                        # Abstain for this position
                        votes.append(Vote(ballot=ballot, position=pos, candidate=None))
                    else:
                        for cid in selected:
                            try:
                                candidate = Candidate.objects.get(pk=cid, position=pos)
                                votes.append(Vote(ballot=ballot, position=pos, candidate=candidate))
                            except Candidate.DoesNotExist:
                                raise ValueError(f"Invalid candidate selected")
                
                Vote.objects.bulk_create(votes)
                return redirect('voting:thank_you', receipt=ballot.receipt)
        
        except IntegrityError:
            return render(request, "voting/already_voted.html", {"election": election})
        except Exception as e:
            return render(request, "voting/error.html", {"message": str(e)})
    
    return render(request, "voting/vote_form.html", {"election": election, "positions": positions})


@login_required
def thank_you(request, receipt):
    """Thank you page after voting."""
    try:
        ballot = Ballot.objects.get(receipt=receipt)
        return render(request, "voting/thank_you.html", {"receipt": receipt, "ballot": ballot})
    except Ballot.DoesNotExist:
        messages.error(request, "Invalid receipt")
        return redirect('voting:home')


def state_leaders_api(request, slug):
    """
    API endpoint: Returns JSON with candidate vote totals for a given election.
    """
    try:
        election = get_object_or_404(Election, slug=slug)
        # aggregate votes per candidate for the FIRST position (President) of the election
        first_position = election.positions.filter(title__icontains="President").first()
        if not first_position:
            return JsonResponse({"error": "No positions found for this election"}, status=400)
        
        # aggregate votes per candidate for the first position only
        results = (
            Candidate.objects.filter(position=first_position)
            .annotate(votes=Count('vote'))
            .values('id', 'name', 'votes')
            .order_by('-votes')
        )
        data = {r['id']: {'name': r['name'], 'votes': r['votes']} for r in results}
        return JsonResponse(data)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=400)


def map_view(request, slug):
    """
    Render a bar chart view showing candidate totals for the election.
    """
    election = get_object_or_404(Election, slug=slug)

    # aggregate votes per candidate for the FIRST position (President) of the election
    first_position = election.positions.filter(title__icontains="President").first()
    if not first_position:
        # If no positions, return empty data
        labels, votes = [], []
    else:
        candidates = (
            Candidate.objects.filter(position=first_position)
            .annotate(votes=Count('vote'))
            .order_by('-votes')
        )
        labels = [c.name for c in candidates]
        votes = [c.votes for c in candidates]

    # pass JSON-encoded lists so template JS can consume them safely
    return render(
        request,
        "voting/map.html",
        {
            "election": election,
            "chart_labels": json.dumps(labels),
            "chart_data": json.dumps(votes),
            "position_title": "President",
        },
    )


def position_results_view(request, slug, position_id):
    """
    Render a bar chart view for a specific position.
    """
    election = get_object_or_404(Election, slug=slug)
    position = get_object_or_404(Position, id=position_id, election=election)

    candidates = (
        Candidate.objects.filter(position=position)
        .annotate(votes=Count('vote'))
        .order_by('-votes')
    )
    labels = [c.name for c in candidates]
    votes = [c.votes for c in candidates]

    # pass JSON-encoded lists so template JS can consume them safely
    return render(
        request,
        "voting/map.html",
        {
            "election": election,
            "chart_labels": json.dumps(labels),
            "chart_data": json.dumps(votes),
            "position_title": position.title,
        },
    )


def all_positions_results(request, slug):
    """
    Render results for the Presidential election with state-level breakdown.
    Filters out other positions.
    """
    election = get_object_or_404(Election, slug=slug)

    # Filter for Presidential position only
    positions = election.positions.filter(title__icontains="President").order_by('id')
    
    if not positions.exists():
        pass

    positions_data = []
    
    # SVG ID Mapping
    STATE_TO_ID = {
        "Abia": "NG-AB", "Adamawa": "NG-AD", "Akwa Ibom": "NG-AK",
        "Anambra": "NG-AN", "Bauchi": "NG-BA", "Bayelsa": "NG-BY",
        "Benue": "NG-BE", "Borno": "NG-BO", "Cross River": "NG-CR",
        "Delta": "NG-DE", "Ebonyi": "NG-EB", "Edo": "NG-ED",
        "Ekiti": "NG-EK", "Enugu": "NG-EN", "FCT": "NG-FC",
        "Gombe": "NG-GO", "Imo": "NG-IM", "Jigawa": "NG-JI",
        "Kaduna": "NG-KD", "Kano": "NG-KN", "Katsina": "NG-KT",
        "Kebbi": "NG-KE", "Kogi": "NG-KO", "Kwara": "NG-KW",
        "Lagos": "NG-LA", "Nasarawa": "NG-NA", "Niger": "NG-NI",
        "Ogun": "NG-OG", "Ondo": "NG-ON", "Osun": "NG-OS",
        "Oyo": "NG-OY", "Plateau": "NG-PL", "Rivers": "NG-RI",
        "Sokoto": "NG-SO", "Taraba": "NG-TA", "Yobe": "NG-YO",
        "Zamfara": "NG-ZA"
    }

    # Get the actual position object to use its ID and Title
    pos = positions.first()
    if pos:
        # REAL DATA AGGREGATION
        candidates = Candidate.objects.filter(position=pos).annotate(total_votes=Count('vote'))
        labels = [c.name for c in candidates]
        data = [c.total_votes for c in candidates]
        
        state_results = {}
        
        # Aggregate votes per state
        # We need to iterate over states and count votes for each candidate in that state
        # This is a bit heavy but fine for this scale
        
        for state_name, svg_id in STATE_TO_ID.items():
            # Get votes for this position in this state
            votes_in_state = Vote.objects.filter(
                position=pos,
                ballot__voter__state=state_name
            ).values('candidate').annotate(count=Count('id'))
            
            # Map candidate ID to count
            vote_counts = {v['candidate']: v['count'] for v in votes_in_state}
            
            # Build the votes array matching the 'candidates' list order
            votes_array = []
            for c in candidates:
                votes_array.append(vote_counts.get(c.id, 0))
            
            total_state_votes = sum(votes_array)
            
            # Determine leader
            leader_idx = -1
            if total_state_votes > 0:
                max_v = max(votes_array)
                # Find index of max_v
                # If tie, takes first one
                leader_idx = votes_array.index(max_v)
            
            state_results[svg_id] = {
                'leader': leader_idx,
                'votes': votes_array,
                'total': total_state_votes
            }

        positions_data.append({
            'id': pos.id,
            'title': pos.title,
            'labels': labels,
            'data': data,
            'state_results': state_results
        })

    # Pass a JSON string to the template and parse in JS to ensure valid JSON
    return render(
        request,
        "voting/results_all.html",
        {
            'election': election,
            'positions_json': json.dumps(positions_data),
        },
    )


def positions_api(request, slug):
    """API endpoint returning JSON with positions and per-candidate counts."""
    election = get_object_or_404(Election, slug=slug)
    positions = list(election.positions.filter(title__icontains="President").order_by('id'))
    result = []
    for pos in positions:
        candidates = (
            Candidate.objects.filter(position=pos)
            .annotate(votes=Count('vote'))
            .order_by('-votes')
        )
        labels = [c.name for c in candidates]
        votes = [c.votes for c in candidates]
        total = sum(votes)
        result.append({
            'id': pos.id,
            'title': pos.title,
            'labels': labels,
            'data': votes,
            'total': total,
        })
    return JsonResponse({'positions': result})


def position_csv(request, slug, position_id):
    """Return a CSV download containing candidate vote counts for a position."""
    election = get_object_or_404(Election, slug=slug)
    position = get_object_or_404(Position, id=position_id, election=election)

    candidates = (
        Candidate.objects.filter(position=position)
        .annotate(votes=Count('vote'))
        .order_by('-votes')
    )

    # Build CSV in-memory
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(['candidate_id', 'candidate_name', 'votes'])
    for c in candidates:
        writer.writerow([c.id, c.name, c.votes])

    buffer.seek(0)
    response = HttpResponse(buffer.getvalue(), content_type='text/csv')
    filename = f"{election.slug}-position-{position.id}-results.csv"
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    return response


@login_required
def stop_election(request, slug):
    """Stop an election immediately (Superuser only)."""
    if not request.user.is_superuser:
        messages.error(request, "You do not have permission to perform this action.")
        return redirect('voting:home')
    
    if request.method == "POST":
        election = get_object_or_404(Election, slug=slug)
        election.end_at = timezone.now()
        election.save()
        messages.success(request, f"Election '{election.title}' has been stopped.")
        return redirect('voting:home')
    
    return redirect('voting:home')


# --- ADMIN VIEWS ---

@user_passes_test(lambda u: u.is_superuser)
def admin_dashboard(request):
    """Admin dashboard to manage elections."""
    elections = Election.objects.all().order_by('-start_at')
    
    if request.method == "POST":
        if 'create_election' in request.POST:
            form = ElectionForm(request.POST)
            if form.is_valid():
                election = form.save(commit=False)
                election.slug = slugify(election.title) + "-" + str(uuid.uuid4())[:8]
                election.is_published = True
                election.save()
                
                # Auto-create President position
                Position.objects.create(election=election, title="President", max_choices=1)
                
                messages.success(request, "Election created successfully!")
                return redirect('voting:admin_dashboard')
        
        elif 'add_candidate' in request.POST:
            election_id = request.POST.get('election_id')
            election = get_object_or_404(Election, id=election_id)
            # Get the President position
            position = election.positions.filter(title__icontains="President").first()
            
            if position:
                form = CandidateForm(request.POST)
                if form.is_valid():
                    candidate = form.save(commit=False)
                    candidate.position = position
                    candidate.save()
                    messages.success(request, f"Candidate {candidate.name} added to {election.title}")
                    return redirect('voting:admin_dashboard')
            else:
                messages.error(request, "No President position found for this election.")

    election_form = ElectionForm()
    candidate_form = CandidateForm()
    
    return render(request, "voting/admin_dashboard.html", {
        "elections": elections,
        "election_form": election_form,
        "candidate_form": candidate_form,
        "states": State.objects.all()
    })


@user_passes_test(lambda u: u.is_superuser)
def extend_election(request, election_id):
    """Extend an election's duration."""
    election = get_object_or_404(Election, id=election_id)
    
    if request.method == "POST":
        new_end_date = request.POST.get('new_end_date')
        if new_end_date:
            election.end_at = new_end_date
            election.save()
            messages.success(request, f"Election '{election.title}' extended.")
        else:
            messages.error(request, "Invalid date provided.")
            
    return redirect('voting:admin_dashboard')


@user_passes_test(lambda u: u.is_superuser)
def reset_database(request):
    """Reset the database: Clear all data except superusers."""
    if request.method == "POST":
        try:
            with transaction.atomic():
                # Delete all votes, ballots, candidates, positions, elections
                Vote.objects.all().delete()
                Ballot.objects.all().delete()
                Candidate.objects.all().delete()
                Position.objects.all().delete()
                Election.objects.all().delete()
                
                # Delete all non-superuser voters
                Voter.objects.filter(is_superuser=False).delete()
                
                messages.success(request, "Database reset successfully! All data cleared.")
        except Exception as e:
            messages.error(request, f"Error resetting database: {str(e)}")
            
    return redirect('voting:admin_dashboard')


@user_passes_test(lambda u: u.is_superuser)
def toggle_election_status(request, election_id, status):
    """
    Toggle election status: 'open' or 'close'.
    open: start=now-1m, end=now+24h
    close: end=now
    """
    election = get_object_or_404(Election, id=election_id)
    now = timezone.now()
    
    if status == 'open':
        election.start_at = now - timedelta(minutes=1)
        election.end_at = now + timedelta(days=1)
        election.is_published = True
        election.save()
        messages.success(request, f"Election '{election.title}' is now OPEN.")
    elif status == 'close':
        election.end_at = now
        election.save()
        messages.success(request, f"Election '{election.title}' is now CLOSED.")
    
    return redirect('voting:admin_dashboard')
