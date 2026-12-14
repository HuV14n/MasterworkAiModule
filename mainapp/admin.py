from django.contrib import admin
from mainapp.models import NewsItem

# Register your models here.
@admin.register(NewsItem)
class NewsItemAdmin(admin.ModelAdmin):
    list_display = ('Title', 'Date')
    search_fields = ('Title', 'Description')
    list_filter = ('Date',)
    ordering = ('-Date',)