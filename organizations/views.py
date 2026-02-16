from django.shortcuts import render, get_object_or_404
from django.views.generic import TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin
from courses.models import Course, Enrollment

class OrganizationDashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'organizations/dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        org = user.organization

        if not org:
            # Handle user without organization (maybe show a generic landing)
            context['no_org'] = True
            return context

        # Org-specific data
        context['organization'] = org
        context['courses'] = Course.objects.filter(organization=org)
        
        # Simple stats
        context['total_students'] = org.users.filter(is_student=True).count()
        context['total_courses'] = context['courses'].count()
        
        return context
