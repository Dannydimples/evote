from django.core.management.base import BaseCommand
from voting.models import State


class Command(BaseCommand):
    help = 'Populate Nigerian states'

    def handle(self, *args, **options):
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
            state, created = State.objects.get_or_create(
                name=name,
                defaults={'code': code}
            )
            if created:
                self.stdout.write(f'Created state: {name}')
            else:
                self.stdout.write(f'State already exists: {name}')

        self.stdout.write(self.style.SUCCESS(f'Successfully populated {len(states)} states!'))
