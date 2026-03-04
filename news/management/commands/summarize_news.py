"""用 AI 对新闻做中文摘要 - 使用 NVIDIA API (免费)"""
import json
import time
import requests
from pathlib import Path
from django.core.management.base import BaseCommand
from news.models import Article


def get_nvidia_key():
    """从 OpenClaw config 获取 NVIDIA API key"""
    conf_path = Path.home() / ".openclaw" / "openclaw.json"
    if conf_path.exists():
        conf = json.loads(conf_path.read_text())
        return conf.get("models", {}).get("providers", {}).get("nvidia", {}).get("apiKey", "")
    return ""


def summarize_to_chinese(title, description, api_key):
    """调用 NVIDIA API 生成中文摘要"""
    prompt = f"""请用1-2句简洁的中文总结这条葡萄牙新闻的核心内容。只输出中文摘要，不要任何前缀或解释。

标题: {title}
内容: {description[:500]}"""

    try:
        resp = requests.post(
            "https://integrate.api.nvidia.com/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": "moonshotai/kimi-k2.5",
                "max_tokens": 200,
                "messages": [{"role": "user", "content": prompt}],
            },
            timeout=30,
        )
        if resp.status_code == 200:
            data = resp.json()
            return data["choices"][0]["message"]["content"].strip()
        else:
            return f"[HTTP {resp.status_code}]"
    except Exception as e:
        return f"[Error: {e}]"


class Command(BaseCommand):
    help = "对没有中文摘要的新闻生成 AI 中文总结"

    def add_arguments(self, parser):
        parser.add_argument("--limit", type=int, default=50, help="最多处理几条")
        parser.add_argument("--force", action="store_true", help="强制重新生成所有摘要")

    def handle(self, *args, **options):
        api_key = get_nvidia_key()
        if not api_key:
            self.stdout.write(self.style.ERROR("找不到 NVIDIA API key"))
            return

        qs = Article.objects.all()
        if not options["force"]:
            qs = qs.filter(summary_zh="")

        articles = list(qs.order_by("-published_at")[:options["limit"]])
        total = len(articles)
        self.stdout.write(f"需要处理 {total} 条新闻...")

        done = 0
        for i, article in enumerate(articles, 1):
            self.stdout.write(f"  [{i}/{total}] {article.title[:50]}...")
            summary = summarize_to_chinese(article.title, article.description, api_key)

            if summary and not summary.startswith("["):
                article.summary_zh = summary
                article.save(update_fields=["summary_zh"])
                done += 1
                self.stdout.write(f"    → {summary[:60]}")
            else:
                self.stdout.write(self.style.WARNING(f"    → 失败: {summary}"))

            # 避免限流
            time.sleep(0.5)

        self.stdout.write(self.style.SUCCESS(f"完成！{done}/{total} 条已生成摘要"))
