import os
import sys
import django

# Add the project root to the python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "evote.settings")
django.setup()

from django.contrib.auth import get_user_model
from voting.models import Voter

User = get_user_model()

def create_superuser():
    username = "admin"
    email = "admin@example.com"
    password = "admin123"
    
    if not User.objects.filter(username=username).exists():
        print(f"Creating superuser '{username}'...")
        try:
            User.objects.create_superuser(
                username=username,
                email=email,
                password=password,
                nin="00000000000",
                state="FCT",
                verified=True
            )
            print(f"Superuser '{username}' created successfully.")
        except Exception as e:
            print(f"Error creating superuser: {e}")
    else:
        print(f"Superuser '{username}' already exists. Resetting password...")
        u = User.objects.get(username=username)
        u.set_password(password)
        u.save()
        print(f"Password for '{username}' set to '{password}'.")

if __name__ == "__main__":
    create_superuser()
