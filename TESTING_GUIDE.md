# E-Voting System - Quick Start Guide

## ✅ Current Status

Your e-voting system is fully set up and ready to use!

### Server Status
- ✅ Django development server running on `http://localhost:8000/`
- ✅ Database initialized with fresh migrations
- ✅ 36 Nigerian states populated
- ✅ Presidential Election 2025 created with 3 positions and 18 candidates
- ✅ Test voter account created

---

## 🚀 Quick Access URLs

| Purpose | URL | Credentials |
|---------|-----|-------------|
| **Home Page** | http://localhost:8000/ | - |
| **Admin Panel** | http://localhost:8000/admin/ | admin / admin123 |
| **Register** | http://localhost:8000/register/ | - |
| **Login** | http://localhost:8000/login/ | testvoter / testvoter123 |

---

## 👤 Available Test Accounts

### Admin Account
```
Username: admin
Password: admin123
Email: admin@evote.local
```
Access: http://localhost:8000/admin/

### Test Voter Account
```
Username: testvoter
Password: testvoter123
Email: testvoter@evote.local
State: Lagos
NIN: 12345678901
Verified: ✓
```

---

## 🗳️ Election Details

### Presidential Election 2025

**Election Information:**
- **Title:** Presidential Election 2025
- **Slug:** presidential-2025
- **Status:** ✅ Published & Open for Voting
- **Voting Period:** Now through November 11, 2025
- **URL:** http://localhost:8000/election/presidential-2025/vote/

**Positions (3):**
1. **President** (1 choice)
   - Bola Ahmed Tinubu (Lagos)
   - Atiku Abubakar (Adamawa)
   - Peter Obi (Akwa Ibom)
   - Rabiu Kwankwaso (Anambra)

2. **Vice President** (1 choice)
   - Kashim Shettima (Adamawa)
   - Yusuf Datti Baba-Ahmed (Akwa Ibom)
   - Jerry Useni (Anambra)
   - Isaac Kipchoge (Lagos)

3. **Senate** (up to 3 choices)
   - Toyin Saraki (Lagos)
   - Esther Nenadi Usman (Adamawa)
   - Ahmed Lawan (Akwa Ibom)
   - Godswill Akpabio (Anambra)
   - Stella Oduagwu (Bauchi)
   - Orji Uzor Kalu (Lagos)
   - Abdulfatai Ahmed (Adamawa)
   - Suleiman Hunkuyi (Akwa Ibom)
   - Nkechi Nwabueze (Anambra)
   - Rose Oche (Bauchi)

**Total Candidates:** 18

---

## 📝 Testing Workflow

### Step 1: View Home Page
1. Go to http://localhost:8000/
2. You should see "Presidential Election 2025" listed as an available election

### Step 2: Login as Test Voter
1. Click "Login" button
2. Enter credentials:
   - Username: `testvoter`
   - Password: `testvoter123`
3. Click "Login"

### Step 3: Cast Your Vote
1. On home page, click "Vote Now" button for "Presidential Election 2025"
2. You'll be presented with the voting form
3. For each position:
   - **President:** Select 1 candidate (radio button)
   - **Vice President:** Select 1 candidate (radio button)
   - **Senate:** Select up to 3 candidates (checkboxes)
4. Click "Submit Vote"

### Step 4: View Receipt
1. After voting, you'll see a confirmation page with your receipt number
2. Save this number for your records
3. Click "Return to Home" to go back

### Step 5: View Live Results (Bar Chart)
1. From home page, click "View Results" button
2. A bar chart will load showing total votes per candidate for the election
3. Hover or inspect bars to see vote counts per candidate

### Step 6: Logout
1. Click the username dropdown in the navbar
2. Click "Logout"

---

## 🔧 Admin Panel Features

### Access Admin Panel
- URL: http://localhost:8000/admin/
- Username: `admin`
- Password: `admin123`

### Available Models
1. **Voters** - View and manage voter accounts
2. **Elections** - Create, edit, and publish elections
3. **Positions** - Manage positions/roles within elections
4. **Candidates** - Manage candidates running for positions
5. **States** - View Nigerian states (read-only)
6. **Ballots** - View submitted votes (audit trail)
7. **Votes** - View individual votes

### Create a New Election (Optional)
1. Go to Admin Panel
2. Click "Elections" → "Add Election"
3. Fill in:
   - **Title:** Name of the election
   - **Slug:** URL-friendly identifier (e.g., `governor-2025`)
   - **Start At:** When voting begins
   - **End At:** When voting ends
   - **Published:** Check this to make it visible
4. Click "Save"

### Add Positions to Election
1. Go to Admin Panel
2. Click "Positions" → "Add Position"
3. Fill in:
   - **Election:** Select the election
   - **Title:** Name of position (e.g., "President")
   - **Max Choices:** Maximum candidates voters can select (1 for single choice)
4. Click "Save"

### Add Candidates to Position
1. Go to Admin Panel
2. Click "Candidates" → "Add Candidate"
3. Fill in:
   - **Position:** Select the position
   - **Name:** Candidate's name
   - **State:** Candidate's home state (optional)
4. Click "Save"

---

## 📊 Viewing Results

### Live Results Map
1. From home page, click "View Results" on any election
2. View color-coded map showing leading candidates by state
3. Click on states to see vote details

### Admin Results
1. Go to Admin Panel
2. Click "Ballots" to see all submitted votes
3. Click "Votes" to see individual vote records

---

## 🎯 Key Features

✅ **Secure Voting:**
- One vote per voter per election
- Receipt-based tracking
- Anonymous ballot submission
- Vote integrity checks

✅ **User-Friendly Interface:**
- Responsive design for mobile
- Clear voting instructions
- Real-time results on map
- Intuitive candidate selection

✅ **Flexible Voting:**
- Single-choice positions (radio buttons)
- Multiple-choice positions (checkboxes)
- Optional voting (abstain option)
- Maximum choice limit enforced

✅ **Results Visualization:**
- Chart.js bar chart (per-election candidate totals)
- Live candidate vote counts
- Color-coded candidate representation

---

## 🛠️ Useful Commands

### View Election Data
```bash
cd c:\Users\hp 650\evote
python manage.py shell
```

Then in the Python shell:
```python
from voting.models import Election, Position, Candidate, Ballot, Vote

# View elections
elections = Election.objects.all()
for e in elections:
    print(f"{e.title} ({e.slug}): {e.is_published}")

# View votes cast
votes = Vote.objects.all()
print(f"Total votes cast: {votes.count()}")

# View ballots
ballots = Ballot.objects.all()
print(f"Total ballots submitted: {ballots.count()}")

exit()
```

### Reset Database (if needed)
```bash
# Delete database file
Remove-Item db.sqlite3

# Recreate database
python manage.py migrate

# Recreate admin
python manage.py createsuperuser

# Recreate states
python manage.py populate_states

# Recreate election
python manage.py populate_election

# Recreate test voter
python manage.py create_test_voter
```

### Create Additional Test Voters
```bash
python manage.py shell
```

Then:
```python
from voting.models import Voter

# Create voter 1
Voter.objects.create_user(
    username='voter1',
    email='voter1@test.local',
    password='voter123',
    nin='11111111111',
    state='Kano',
    verified=True
)

# Create voter 2
Voter.objects.create_user(
    username='voter2',
    email='voter2@test.local',
    password='voter123',
    nin='22222222222',
    state='Rivers',
    verified=True
)

exit()
```

---

## ⚠️ Troubleshooting

### Server Won't Start
```bash
# Make sure you're in the correct directory
cd c:\Users\hp 650\evote

# Start server again
python manage.py runserver 0.0.0.0:8000
```

### Database Errors
```bash
# Reset everything
Remove-Item db.sqlite3
python manage.py migrate
python manage.py populate_states
python manage.py populate_election
python manage.py create_test_voter
```

### Static Files Not Loading
```bash
python manage.py collectstatic --noinput
```

### Login Not Working
1. Make sure you're using correct credentials
2. Check that test voter account exists:
   ```bash
   python manage.py create_test_voter
   ```

### Results Not Showing
1. Check browser console for errors (F12)
2. Make sure static files are collected:
   ```bash
   python manage.py collectstatic --noinput
   ```

---

## 📞 Support

For issues or questions, check:
1. Django logs in terminal where server is running
2. Browser console (F12) for JavaScript errors
3. Admin panel to verify data exists
4. Database by running `python manage.py shell`

---

## 🎉 You're Ready!

Your e-voting system is **fully operational**. 

**Start testing now:**
1. Open http://localhost:8000/
2. Login with testvoter / testvoter123
3. Cast your vote
4. View live results (chart)

Enjoy! 🗳️✨
