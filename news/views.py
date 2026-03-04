from django.shortcuts import render
from django.http import JsonResponse
from django.core.paginator import Paginator
from .models import Article, NewsSource


def index(request):
    """首页 - 新闻列表"""
    category = request.GET.get('category', '')
    articles = Article.objects.select_related('source')

    if category:
        articles = articles.filter(category__iexact=category)

    paginator = Paginator(articles, 20)
    page = paginator.get_page(request.GET.get('page', 1))

    categories = (
        Article.objects
        .values_list('category', flat=True)
        .distinct()
        .order_by('category')
    )

    return render(request, 'news/index.html', {
        'page': page,
        'categories': categories,
        'current_category': category,
    })


def api_articles(request):
    """API - 返回 JSON 格式的新闻"""
    category = request.GET.get('category', '')
    limit = min(int(request.GET.get('limit', 20)), 100)
    offset = int(request.GET.get('offset', 0))

    articles = Article.objects.select_related('source')
    if category:
        articles = articles.filter(category__iexact=category)

    articles = articles[offset:offset + limit]

    data = [{
        'id': a.id,
        'title': a.title,
        'link': a.link,
        'description': a.description,
        'category': a.category,
        'image_url': a.image_url,
        'source': a.source.name,
        'published_at': a.published_at.isoformat() if a.published_at else None,
    } for a in articles]

    return JsonResponse({'articles': data, 'count': len(data)})


def api_categories(request):
    """API - 返回所有分类"""
    categories = list(
        Article.objects
        .values_list('category', flat=True)
        .distinct()
        .order_by('category')
    )
    return JsonResponse({'categories': categories})
