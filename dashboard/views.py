from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import DetailView, ListView, TemplateView

from routers.models import MikrotikRouter


class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'dashboard/index.html'


class RouterListView(LoginRequiredMixin, ListView):
    model = MikrotikRouter
    template_name = 'dashboard/routers.html'
    context_object_name = 'routers'

    def get_queryset(self):
        user = self.request.user
        if user.is_admin_role:
            return MikrotikRouter.objects.all().prefetch_related('interfaces')
        return MikrotikRouter.objects.filter(owner=user).prefetch_related('interfaces')


class RouterDetailView(LoginRequiredMixin, DetailView):
    model = MikrotikRouter
    template_name = 'dashboard/router_detail.html'
    context_object_name = 'router'

    def get_queryset(self):
        user = self.request.user
        if user.is_admin_role:
            return MikrotikRouter.objects.all()
        return MikrotikRouter.objects.filter(owner=user)


class ReportsView(LoginRequiredMixin, TemplateView):
    template_name = 'dashboard/reports.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        if user.is_admin_role:
            context['routers'] = MikrotikRouter.objects.all()
        else:
            context['routers'] = MikrotikRouter.objects.filter(owner=user)
        return context
