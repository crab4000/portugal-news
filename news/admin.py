from django.contrib import admin
from .models import NewsSource, Article


@admin.register(NewsSource)
class NewsSourceAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'enabled', 'last_fetched']
    list_filter = ['enabled', 'category']


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'source', 'published_at']
    list_filter = ['category', 'source']
    search_fields = ['title', 'description']
    date_hierarchy = 'published_at'
