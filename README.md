# Nigeria E-Voting System

A Django-based secure electronic voting system for Nigerian elections with real-time results and chart visualization.

## Features

- 🔐 Secure voter registration with NIN verification
- 🗳️ Anonymous ballot casting with receipt tracking
-  Live candidate rankings (bar chart visualization)
- 🔑 Role-based access control
- ✅ Multiple choice voting support
- 📱 Responsive mobile-friendly interface

## Requirements

- Python 3.9+
- Django 5.2.8
- Django REST Framework
- Requests
- Bootstrap 5.3
- Chart.js

## Installation

### 1. Clone the Repository

```bash
git clone <repository-url>
cd evote
```

### 2. Create Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Database

```bash
# Create migrations
python manage.py makemigrations

# Run migrations
python manage.py migrate
```

### 5. Create Superuser

```bash
python manage.py createsuperuser
```

Follow the prompts to create an admin account.

### 6. Create States

Access the Django admin and create Nigerian states:

```bash
python manage.py shell
```

Then in the Python shell:

```python
from voting.models import State

states = [
    ("Abia", "AB"), ("Adamawa", "AD"), ("Akwa Ibom", "AK"),
    ("Anambra", "AN"), ("Bauchi", "BA"), ("Bayelsa", "BY"),
    ("Benue", "BE"), ("Borno", "BO"), ("Cross River", "CR"),
    ("Delta", "DE"), ("Ebonyi", "EB"), ("Edo", "ED"),
    ("Ekiti", "EK"), ("Enugu", "EN"), ("FCT", "FC"),
    ("Gombe", "GM"), ("Imo", "IM"), ("Jigawa", "JG"),
    ("Kaduna", "KD"), ("Kano", "KN"), ("Katsina", "KT"),
    ("Kebbi", "KE"), ("Kogi", "KG"), ("Kwara", "KW"),
    ("Lagos", "LA"), ("Nasarawa", "NA"), ("Niger", "NI"),
    ("Ogun", "OG"), ("Ondo", "ON"), ("Osun", "OS"),
    ("Oyo", "OY"), ("Plateau", "PL"), ("Rivers", "RI"),
    ("Sokoto", "SO"), ("Taraba", "TA"), ("Yobe", "YB"),
    ("Zamfara", "ZA")
]

for name, code in states:
    State.objects.create(name=name, code=code)

print("States created successfully!")
```

Exit with `exit()`

### 7. Collect Static Files

```bash
python manage.py collectstatic --noinput
```

## Running the Server

```bash
python manage.py runserver
```

Visit http://localhost:8000 in your browser.

## Usage

### Admin Interface

Access Django admin at http://localhost:8000/admin

Create elections and positions:
1. Create an **Election** with title, slug, start/end times
2. Create **Positions** for that election
3. Create **Candidates** for each position
4. Set election as published to make it active

### Voter Registration

1. Click "Register" on the home page
2. Enter username, email, NIN (11 digits for testing)
3. Select your state
4. Create password
5. Complete registration

### Voting

1. Login with your credentials
2. Click "Vote Now" on an open election
3. Select candidates for each position
4. Submit and receive receipt

### Viewing Results

Click "View Results" on any election to see:
- Bar chart showing total votes per candidate for the election
- Live vote counts updated in real-time

## Project Structure

```
evote/
├── evote/                 # Project settings
│   ├── settings.py       # Django configuration
│   ├── urls.py           # Main URL routing
│   └── wsgi.py           # WSGI application
│
├── voting/                # Main app
│   ├── models.py         # Database models
│   ├── views.py          # View logic
│   ├── urls.py           # App URL routing
│   ├── admin.py          # Admin configuration
│   ├── templates/        # HTML templates
│   │   ├── base.html
│   │   └── voting/
│   │       ├── home.html
│   │       ├── register.html
│   │       ├── login.html
│   │       ├── vote_form.html
│   │       ├── thank_you.html
│   │       ├── map.html  # renders a Chart.js bar chart with election totals
│   │       ├── closed.html
│   │       └── error.html
│   └── static/
│       └── voting/
            # GeoJSON map data removed; chart visualization is used instead
│
├── manage.py             # Django management
├── db.sqlite3            # SQLite database
└── requirements.txt      # Python dependencies
```

## Models

### Voter
Custom user model with NIN and state information.

### Election
Represents an election event with start/end times.

### Position
A role to vote for within an election (e.g., President, Governor).

### Candidate
A person running for a position.

### Ballot
Represents a submitted vote collection from a voter.

### Vote
Individual vote for a candidate in a specific position.

## API Endpoints

### Get Election Results (candidate totals)
```
GET /api/elections/<slug>/state-leaders/
```

Returns JSON with total votes per candidate for the election (used by the chart view):
```json
{
  "1": { "candidate_name": "John Doe", "votes": 150 },
  "2": { "candidate_name": "Jane Smith", "votes": 120 }
}
```

## Security Notes

- Votes are anonymous after submission
- One vote per voter per election (enforced by database constraint)
- NIN verification prevents duplicate registrations
- CSRF protection enabled
- Passwords hashed with Django's default algorithm
- Use HTTPS in production

## Testing

For testing purposes, NIN verification accepts any 11-digit number. 

To test with a real API, update `verify_nin()` in `voting/views.py` to call your NIN verification service.

## Troubleshooting

### Migration Issues
```bash
python manage.py migrate voting zero
python manage.py migrate
```

### Static Files Not Loading
```bash
python manage.py collectstatic --clear --noinput
```

### Database Errors
```bash
rm db.sqlite3
python manage.py migrate
```

## Production Deployment

Before deploying to production:

1. Set `DEBUG = False` in settings.py
2. Set a strong `SECRET_KEY`
3. Configure `ALLOWED_HOSTS`
4. Use PostgreSQL instead of SQLite
5. Set up HTTPS/SSL
6. Configure email backend for password resets
7. Set up proper logging
8. Use environment variables for sensitive settings

## License

This project is proprietary. All rights reserved.

## Support

For support, contact the development team.
