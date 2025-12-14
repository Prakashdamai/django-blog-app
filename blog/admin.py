from django.contrib import admin
from .models import Post, Author


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ('title', 'content', 'author', 'updated_at', 'created_at')
    list_filter = ('author',)
    search_fields = ('title', 'content', 'author__username')


@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    list_display = ('user',)
