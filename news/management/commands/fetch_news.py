from django.core.management.base import BaseCommand
from news.feeds import init_sources, fetch_all


class Command(BaseCommand):
    help = "从 RTP RSS 抓取最新葡萄牙新闻"

    def handle(self, *args, **options):
        self.stdout.write("初始化新闻源...")
        created = init_sources()
        if created:
            self.stdout.write(f"  新增 {created} 个源")

        self.stdout.write("开始抓取新闻...")
        total = fetch_all()
        self.stdout.write(self.style.SUCCESS(f"完成！共抓取 {total} 条新文章"))
