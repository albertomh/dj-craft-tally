from django.core.management import call_command


def test_migrations_match_models(db):
    call_command("makemigrations", "crafttally", check=True, dry_run=True)
