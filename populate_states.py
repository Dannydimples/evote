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

print(f"Created {len(states)} states successfully!")
