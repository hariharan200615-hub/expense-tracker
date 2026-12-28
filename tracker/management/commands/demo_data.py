from datetime import timedelta
from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.utils import timezone
from tracker.models import Bill, Budget, Profile, Transaction

class Command(BaseCommand):
    help = "Create the demo user with sample money data (safe to run again)."

    def handle(self, *args, **options):
        user, _ = User.objects.get_or_create(username="demo")
        user.set_password("Demo@12345")
        user.save()
        for model in (Transaction, Budget, Bill):
            model.objects.filter(user=user).delete()
        today = timezone.localdate()
        rows = [("Salary", 45000, "income", "Salary"), ("House rent", 12000, "expense", "Rent"),
                ("Groceries", 4200, "expense", "Food"), ("Electricity", 1850, "expense", "Bills"),
                ("Bus pass", 900, "expense", "Travel"), ("New shoes", 2600, "expense", "Shopping")]
        for title, amount, kind, category in rows:
            Transaction.objects.create(user=user, title=title, amount=amount, kind=kind,
                                       category=category, date=today)
        for category, limit in [("Food", 6000), ("Shopping", 2000), ("Bills", 3000)]:
            Budget.objects.create(user=user, category=category, limit=limit)
        for name, amount, days in [("Internet", 799, 3), ("Phone recharge", 299, 11)]:
            Bill.objects.create(user=user, name=name, amount=amount, due=today + timedelta(days=days))
        Profile.objects.update_or_create(user=user, defaults={"savings_goal": 30000})
        self.stdout.write("Demo ready. Username: demo  Password: Demo@12345")
