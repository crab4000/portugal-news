"""RSS Feed 采集器 - 从 RTP 等葡萄牙新闻源抓取新闻"""
import re
import feedparser
from datetime import datetime
from email.utils import parsedate_to_datetime
from django.utils import timezone
from .models import NewsSource, Article


# RTP 新闻 RSS 源
RTP_FEEDS = [
    {"name": "RTP - Últimas", "url": "https://www.rtp.pt/noticias/rss", "category": "Geral"},
    {"name": "RTP - País", "url": "https://www.rtp.pt/noticias/pais/rss", "category": "País"},
    {"name": "RTP - Mundo", "url": "https://www.rtp.pt/noticias/mundo/rss", "category": "Mundo"},
    {"name": "RTP - Política", "url": "https://www.rtp.pt/noticias/politica/rss", "category": "Política"},
    {"name": "RTP - Economia", "url": "https://www.rtp.pt/noticias/economia/rss", "category": "Economia"},
    {"name": "RTP - Desporto", "url": "https://www.rtp.pt/noticias/desporto/rss", "category": "Desporto"},
    {"name": "RTP - Cultura", "url": "https://www.rtp.pt/noticias/cultura/rss", "category": "Cultura"},
    {"name": "RTP - Tecnologia", "url": "https://www.rtp.pt/noticias/tecnologia/rss", "category": "Tecnologia"},
]


def extract_image_from_description(description):
    """从 RSS description 中提取图片 URL"""
    if not description:
        return ""
    match = re.search(r'<img[^>]+src=["\']([^"\']+)["\']', description)
    return match.group(1) if match else ""


def clean_description(description):
    """清理 HTML 标签，只保留纯文本"""
    if not description:
        return ""
    text = re.sub(r'<[^>]+>', '', description)
    text = re.sub(r'\s+', ' ', text).strip()
    return text


def parse_date(date_str):
    """解析 RSS 日期"""
    if not date_str:
        return None
    try:
        dt = parsedate_to_datetime(date_str)
        if timezone.is_naive(dt):
            dt = timezone.make_aware(dt)
        return dt
    except Exception:
        return None


def init_sources():
    """初始化 RTP RSS 源到数据库"""
    created = 0
    for feed in RTP_FEEDS:
        _, was_created = NewsSource.objects.get_or_create(
            rss_url=feed["url"],
            defaults={"name": feed["name"], "category": feed["category"]}
        )
        if was_created:
            created += 1
    return created


def fetch_feed(source):
    """抓取单个 RSS 源的新闻"""
    feed = feedparser.parse(source.rss_url)
    new_count = 0

    for entry in feed.entries:
        link = entry.get("link", "")
        if not link:
            continue

        # 跳过已存在的文章
        if Article.objects.filter(link=link).exists():
            continue

        description_raw = entry.get("description", "")
        image_url = extract_image_from_description(description_raw)
        description = clean_description(description_raw)

        # 过滤掉默认占位图
        if image_url and "default_rtpnoticias" in image_url:
            image_url = ""

        Article.objects.create(
            source=source,
            title=entry.get("title", "Sem título"),
            link=link,
            description=description,
            category=entry.get("category", source.category),
            image_url=image_url,
            published_at=parse_date(entry.get("published")),
        )
        new_count += 1

    source.last_fetched = timezone.now()
    source.save(update_fields=["last_fetched"])
    return new_count


def fetch_all():
    """抓取所有启用的源"""
    sources = NewsSource.objects.filter(enabled=True)
    total = 0
    for source in sources:
        try:
            count = fetch_feed(source)
            total += count
            print(f"  ✓ {source.name}: {count} 条新文章")
        except Exception as e:
            print(f"  ✗ {source.name}: {e}")
    return total
