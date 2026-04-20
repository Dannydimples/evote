from django.core.management.commands.runserver import Command as RunServerCommand
from django.core.management import call_command
import os


class Command(RunServerCommand):
    def add_arguments(self, parser):
        super().add_arguments(parser)
        parser.add_argument(
            '--no-reset',
            action='store_true',
            dest='no_reset',
            help='Do not reset database on startup',
        )

    def handle(self, *args, **options):
        # Only reset on initial server startup, not on code reload
        if not options.get('no_reset'):
            reset_marker = '.reset_marker'
            if not os.path.exists(reset_marker):
                self.stdout.write(self.style.WARNING('\n🔄 Resetting database...\n'))
                try:
                    call_command('reset_db', verbosity=1)
                    # Create marker file to indicate reset has been done
                    open(reset_marker, 'w').close()
                except Exception as e:
                    self.stdout.write(self.style.ERROR(f'Error during reset: {e}'))
                    self.stdout.write(self.style.WARNING('Continuing with server startup...\n'))
            else:
                self.stdout.write(self.style.SUCCESS('📊 Database intact, resuming...\n'))
        else:
            self.stdout.write(self.style.WARNING('Skipping database reset.\n'))
        
        self.stdout.write(self.style.SUCCESS('\n🚀 Starting Django server...\n'))
        super().handle(*args, **options)
