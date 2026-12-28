import csv
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.db.models import Sum
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from .forms import BillForm, BudgetForm, ProfileForm, TransactionForm
from .models import Bill, Budget, Profile, Transaction
from django.utils import timezone

@login_required
def home(request):
    mine = Transaction.objects.filter(user=request.user)
    edit = None
    if request.GET.get("edit", "").isdigit():
        edit = get_object_or_404(mine, pk=request.GET["edit"])
    budgeting = "limit" in request.POST
    form = TransactionForm(None if budgeting else request.POST or None, instance=edit)
    budget_form = BudgetForm(request.POST if budgeting else None)
    if budgeting and budget_form.is_valid():
        Budget.objects.update_or_create(user=request.user,
            category=budget_form.cleaned_data["category"],
            defaults={"limit": budget_form.cleaned_data["limit"]})
        return redirect("home")
    if not budgeting and form.is_valid():
        form.instance.user = request.user
        form.save()
        return redirect("home")

    def total(qs):
        return qs.aggregate(s=Sum("amount"))["s"] or 0

    today = timezone.localdate()
    spent = mine.filter(kind="expense")
    month = spent.filter(date__year=today.year, date__month=today.month)
    income, expense = total(mine.filter(kind="income")), total(spent)
    cats = list(month.values("category").annotate(total=Sum("amount")).order_by("-total"))
    top = max([c["total"] for c in cats], default=0)
    for c in cats:
        c["height"] = round(c["total"] / top * 100)
    budgets = []
    for bud in Budget.objects.filter(user=request.user):
        used = total(month.filter(category=bud.category))
        budgets.append({"category": bud.category, "limit": bud.limit, "used": used,
                        "percent": min(round(used / bud.limit * 100), 100), "over": used > bud.limit})
    colors = ["#ff8a2a", "#3ec7e0", "#e85d9e", "#8bd450", "#a78bfa", "#ffd23f", "#ff6b6b"]
    month_total, start, stops = total(month), 0, []
    for c, color in zip(cats, colors):
        end = start + float(c["total"] / month_total * 100)
        c["color"], c["share"] = color, round(end - start)
        stops.append(f"{color} {start:.2f}% {end:.2f}%")
        start = end
    month_income = total(mine.filter(kind="income", date__year=today.year, date__month=today.month))
    saved = round((month_income - month_total) / month_income * 100) if month_income else None
    goal = Profile.objects.get_or_create(user=request.user)[0].savings_goal
    saved_amount = month_income - month_total
    goal_percent = max(0, min(round(saved_amount / goal * 100), 100)) if goal else 0
    q = request.GET.get("q", "")
    cat = request.GET.get("cat", "")
    items = mine
    if q:
        items = items.filter(title__icontains=q)
    if cat:
        items = items.filter(category=cat)
    if not (q or cat):
        items = items[:8]
    return render(request, "home.html", {
        "form": form, "budget_form": budget_form, "edit": edit, "q": q, "items": items,
        "income": income, "expense": expense, "balance": income - expense,
        "month_spent": month_total, "donut": ", ".join(stops), "saved": saved,
        "daily": round(month_total / today.day), "biggest": month.order_by("-amount").first(),
        "cat": cat, "goal": goal, "saved_amount": saved_amount, "goal_percent": goal_percent, "categories": [c for c, _ in Transaction.CATEGORIES], "cats": cats, "budgets": budgets,
        "over": [b["category"] for b in budgets if b["over"]]})

@login_required
@require_POST
def delete(request, pk):
    get_object_or_404(Transaction, pk=pk, user=request.user).delete()
    return redirect("home")

@login_required
def export(request):
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="transactions.csv"'
    writer = csv.writer(response)
    writer.writerow(["Date", "Title", "Type", "Category", "Amount"])
    for t in Transaction.objects.filter(user=request.user):
        writer.writerow([t.date, t.title, t.kind, t.category, t.amount])
    return response

def signup(request):
    form = UserCreationForm(request.POST or None, initial={"username": request.GET.get("email", "")})
    if request.method == "POST" and form.is_valid():
        login(request, form.save())
        return redirect("home")
    return render(request, "registration/signup.html", {"form": form})

@login_required
def preferences(request):
    profile = Profile.objects.get_or_create(user=request.user)[0]
    form = ProfileForm(request.POST or None, instance=profile)
    if form.is_valid():
        form.save()
        messages.success(request, "Settings saved.")
        return redirect("settings")
    return render(request, "settings.html", {"form": form})

def about(request):
    return render(request, "about.html")

def landing(request):
    return render(request, "landing.html")

@login_required
def bills(request):
    form = BillForm(request.POST or None)
    if form.is_valid():
        form.instance.user = request.user
        form.save()
        return redirect("bills")
    return render(request, "bills.html", {"form": form, "today": timezone.localdate(),
                  "bills": Bill.objects.filter(user=request.user)})

@login_required
@require_POST
def pay(request, pk):
    bill = get_object_or_404(Bill, pk=pk, user=request.user, paid=False)
    bill.paid = True
    bill.save()
    Transaction.objects.create(user=request.user, title=bill.name, amount=bill.amount, category="Bills")
    return redirect("bills")

@login_required
def report(request):
    today = timezone.localdate()
    month = request.GET.get("month") or today.strftime("%Y-%m")
    try:
        year, number = (int(x) for x in month.split("-"))
    except ValueError:
        year, number, month = today.year, today.month, today.strftime("%Y-%m")
    items = Transaction.objects.filter(user=request.user, date__year=year, date__month=number)
    total = lambda kind: items.filter(kind=kind).aggregate(s=Sum("amount"))["s"] or 0
    income, expense = total("income"), total("expense")
    rows = items.filter(kind="expense").values("category").annotate(total=Sum("amount")).order_by("-total")
    return render(request, "report.html", {"month": month, "rows": rows, "income": income,
                  "expense": expense, "saved": income - expense})

@login_required
def diagrams(request):
    return render(request, "diagrams.html")
