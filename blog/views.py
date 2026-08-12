from django.shortcuts import render, get_object_or_404
from django.views.decorators.cache import never_cache
from django.core.paginator import Paginator
from .models import Post


@never_cache
def renderPosts(request):
    posts_list = Post.objects.order_by("-date")
    total_posts = posts_list.count()
    paginator = Paginator(posts_list, 6)
    page_number = request.GET.get('page')
    posts = paginator.get_page(page_number)
    return render(request, "blog.html", {"posts": posts, "total_posts": total_posts})


@never_cache
def post_detail(request, post_id):
    post = get_object_or_404(Post, pk=post_id)
    return render(request, "post_detail.html", {"post": post})
