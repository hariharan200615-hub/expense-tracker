from django import forms
from .models import Budget, Profile, Transaction

class TransactionForm(forms.ModelForm):
    class Meta:
        model = Transaction
        fields = ["title", "amount", "kind", "category", "date"]
        widgets = {"date": forms.DateInput(attrs={"type": "date"})}

class BudgetForm(forms.ModelForm):
    class Meta:
        model = Budget
        fields = ["category", "limit"]

class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ["currency", "theme", "savings_goal"]

from .models import Bill

class BillForm(forms.ModelForm):
    class Meta:
        model = Bill
        fields = ["name", "amount", "due"]
        widgets = {"due": forms.DateInput(attrs={"type": "date"})}
