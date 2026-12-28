from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone

class Transaction(models.Model):
    KINDS = [("expense", "Expense"), ("income", "Income")]
    CATEGORIES = [(c, c) for c in ["Food", "Travel", "Rent", "Bills", "Shopping", "Salary", "Other"]]
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    title = models.CharField(max_length=100)
    amount = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0.01)])
    kind = models.CharField(max_length=7, choices=KINDS, default="expense")
    category = models.CharField(max_length=20, choices=CATEGORIES, default="Food")
    date = models.DateField(default=timezone.localdate)

    class Meta:
        ordering = ["-date", "-id"]

class Budget(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    category = models.CharField(max_length=20, choices=Transaction.CATEGORIES)
    limit = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(1)])

class Profile(models.Model):
    CURRENCIES = [("₹", "Rupee (₹)"), ("$", "Dollar ($)"), ("€", "Euro (€)"), ("£", "Pound (£)")]
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    currency = models.CharField("Currency symbol", max_length=1, choices=CURRENCIES, default="₹")
    theme = models.CharField(max_length=5, choices=[("dark", "Dark"), ("light", "Light")], default="dark")
    savings_goal = models.PositiveIntegerField("Monthly savings goal", default=0)

class Bill(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    amount = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0.01)])
    due = models.DateField("Due date")
    paid = models.BooleanField(default=False)

    class Meta:
        ordering = ["paid", "due"]
