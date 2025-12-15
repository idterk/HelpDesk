from django import forms
from .models import Ticket, Message

class TicketCreateForm(forms.ModelForm):
    class Meta:
        model = Ticket
        fields = ['title', 'description', 'priority']

class MessageForm(forms.ModelForm):
    class Meta:
        model = Message
        fields = ['text']
        widgets = {
            'text': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Напишите ответ...'})
        }

class MessageForm(forms.ModelForm):
    class Meta:
        model = Message
        fields = ['text', 'file']
        widgets = {
            'text': forms.Textarea(attrs={'rows': 2, 'placeholder': 'Напишите сообщение...'}),
            'file': forms.FileInput(attrs={
                'class': 'text-sm text-gray-500 inline-block '
                         'file:mr-4 file:py-2 file:px-4 file:rounded-full file:border-0 '
                         'file:text-sm file:font-semibold file:bg-indigo-50 file:text-indigo-700 hover:file:bg-indigo-100'
            }),
        }