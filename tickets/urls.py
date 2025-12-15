from django.urls import path
from .views import DashboardView, TicketCreateView, TicketDetailView, SignUpView, TicketUpdateView, TicketDeleteView

urlpatterns = [
    path('', DashboardView.as_view(), name='dashboard'),
    path('signup/', SignUpView.as_view(), name='signup'),
    path('new/', TicketCreateView.as_view(), name='create_ticket'),
    path('<int:pk>/', TicketDetailView.as_view(), name='ticket_detail'),
    path('<int:pk>/edit/', TicketUpdateView.as_view(), name='ticket_edit'),
    path('<int:pk>/delete/', TicketDeleteView.as_view(), name='ticket_delete'),
]