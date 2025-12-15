from django.contrib.auth.forms import UserCreationForm
from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import ListView, CreateView, DetailView
from django.views.generic.edit import FormMixin
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.urls import reverse_lazy, reverse
from django.db.models import Q
from .models import Ticket, Message
from .forms import TicketCreateForm, MessageForm
from django.db.models import Case, When, Value, IntegerField
from django.views.generic import UpdateView, DeleteView

class SignUpView(CreateView):
    form_class = UserCreationForm
    success_url = reverse_lazy('login')
    template_name = 'registration/signup.html'

# Список тикетов
class DashboardView(LoginRequiredMixin, ListView):
    model = Ticket
    template_name = 'tickets/dashboard.html'
    context_object_name = 'tickets'
    paginate_by = 10

    def get_queryset(self):
        # Если пользователь - видит все тикеты
        if self.request.user.is_staff:
            return Ticket.objects.all().order_by('-created_at')
        # Обычный клиент видит только свои
        return Ticket.objects.filter(creator=self.request.user).order_by('-created_at')


# Создание тикета
class TicketCreateView(LoginRequiredMixin, CreateView):
    model = Ticket
    form_class = TicketCreateForm
    template_name = 'tickets/create_ticket.html'
    success_url = reverse_lazy('dashboard')

    def form_valid(self, form):
        form.instance.creator = self.request.user
        return super().form_valid(form)

class TicketDetailView(LoginRequiredMixin, UserPassesTestMixin, FormMixin, DetailView):
    model = Ticket
    template_name = 'tickets/ticket_detail.html'
    context_object_name = 'ticket'
    form_class = MessageForm

    # Проверка прав доступа
    def test_func(self):
        ticket = self.get_object()
        return self.request.user == ticket.creator or self.request.user.is_staff

    def get_success_url(self):
        return reverse('ticket_detail', kwargs={'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['form'] = self.get_form()
        context['messages'] = self.object.messages.all().order_by('created_at')
        return context

    # Обработка отправки сообщения
    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        form = self.get_form()

        if form.is_valid():
            message = form.save(commit=False)
            message.ticket = self.object
            message.sender = self.request.user
            message.save()

            if request.user.is_staff and self.object.status == 'open':
                self.object.status = 'in_progress'
                self.object.save()

            return self.form_valid(form)
        else:
            return self.form_invalid(form)


class DashboardView(LoginRequiredMixin, ListView):
    model = Ticket
    template_name = 'tickets/dashboard.html'
    context_object_name = 'tickets'
    paginate_by = 10

    def get_queryset(self):
        if self.request.user.is_staff:
            queryset = Ticket.objects.all()
        else:
            queryset = Ticket.objects.filter(creator=self.request.user)

        sort_by = self.request.GET.get('sort', 'date_desc')

        if sort_by == 'priority':
            queryset = queryset.annotate(
                priority_val=Case(
                    When(priority='high', then=Value(3)),
                    When(priority='medium', then=Value(2)),
                    When(priority='low', then=Value(1)),
                    output_field=IntegerField(),
                )
            ).order_by('-priority_val', '-created_at')
        elif sort_by == 'date_asc':
            queryset = queryset.order_by('created_at')
        else:
            queryset = queryset.order_by('-created_at')

        return queryset


class TicketUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Ticket
    fields = ['status', 'priority', 'assigned_to']
    template_name = 'tickets/ticket_form.html'

    def test_func(self):
        return self.request.user.is_staff

    def get_success_url(self):
        return reverse('ticket_detail', kwargs={'pk': self.object.pk})


class TicketDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Ticket
    template_name = 'tickets/ticket_confirm_delete.html'
    success_url = reverse_lazy('dashboard')

    def test_func(self):
        return self.request.user.is_staff