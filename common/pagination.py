"""Общие функции для постраничного вывода."""

from django.core.paginator import Paginator

from common.constants import PAGE_SIZE


def get_page(queryset, request):
    """Возвращает страницу queryset по параметру page из запроса."""
    paginator = Paginator(queryset, PAGE_SIZE)
    return paginator.get_page(request.GET.get("page"))
