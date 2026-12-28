from django.core.management.base import BaseCommand
from django.db import connection
from api.models import KnowledgeDocument,KnowledgeIndexRun


class Command(BaseCommand):
    help="Show published curriculum coverage and vector size"

    def handle(self,**options):
        self.stdout.write("Active documents: "+str(KnowledgeDocument.objects.filter(active=True).count()))
        with connection.cursor() as c:
            c.execute("""SELECT embedding_model,version,dimensions,count(*),sum(pg_column_size(embedding))
                         FROM api_knowledgechunk WHERE active GROUP BY 1,2,3""")
            for model,version,dim,count,size in c.fetchall():
                self.stdout.write(f"{model} {version}: {count} x {dim}, {size} vector bytes")
        for r in KnowledgeIndexRun.objects.order_by("-pk")[:3]:
            self.stdout.write(f"{r.status} {r.processed} docs, {r.stats.get('generated',0)} generated, "
                              f"{r.skipped} skipped, {r.stats.get('seconds','-')} seconds {r.error}")
