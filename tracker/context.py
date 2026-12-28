from django.urls import NoReverseMatch, reverse
from .models import Profile

TABS = [
    ("Home", "/", ("/",)),
    ("Dashboard", "/dashboard/", ("/dashboard/",)),
    ("Add transaction", "/dashboard/#add", ()),
    ("Budgets", "/dashboard/#budgets", ()),
    ("History", "/dashboard/#history", ()),
    ("Export CSV", "export", ("/export/",)),
    ("Bill reminders", "bills", ("/bills/",)),
    ("Monthly report", "report", ("/report/",)),
    ("Diagrams", "diagrams", ("/diagrams/",)),
    ("⚙ Settings", "settings", ("/settings/", "/password/")),
    ("About us", "about", ("/about/",)),
]


def _url(target):
    if target.startswith("/"):
        return target
    try:
        return reverse(target)
    except NoReverseMatch:
        return "/"


def profile(request):
    if not request.user.is_authenticated:
        return {}
    path = request.path
    tabs = [
        {"label": label, "url": _url(target), "active": path in active}
        for label, target, active in TABS
    ]
    return {"profile": Profile.objects.get_or_create(user=request.user)[0], "tabs": tabs}
