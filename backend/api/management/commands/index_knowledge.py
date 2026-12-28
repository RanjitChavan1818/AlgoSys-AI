from django.core.management.base import BaseCommand
from api.knowledge.indexing import index


class Command(BaseCommand):
    help="Validate and synchronize the public course index"

    def add_arguments(self,parser):
        parser.add_argument("--dry-run",action="store_true")
        parser.add_argument("--rebuild",action="store_true")

    def handle(self,**opts):
        index(self.stdout.write,opts["dry_run"],opts["rebuild"])
