"""Create the fake data for the screenshots. Started by run.sh."""

# ruff: noqa: E402

import datetime as dt

import django

django.setup()

from shot_session import save_session

from django.utils.timezone import localdate, now

from app_utils.testdata_factories import (
    EveCharacterFactory,
    EveCorporationInfoFactory,
)

from inactivity.models import InactivityPing, InactivityPingConfig, LeaveOfAbsence
from inactivity.tests.factories import UserMainManagerFactory, UserMainRequestorFactory

# The ID decides which portrait is shown. These belong to NPC agents,
# while a random ID could show a real player.
FIRST_CHARACTER_ID = 3008416
CHARACTER_ID_STEP = 7

CORPORATIONS = {
    "COPLN": "Copper Lantern Industries",
    "QHLOG": "Quiet Harbor Logistics",
    "9MERI": "Ninth Meridian Patrol",
}
MANAGER = "Mirela Tashkent"
MEMBERS = {
    "Oren Valdrik": "COPLN",
    "Suvi Halloran": "QHLOG",
    "Dax Ferrowin": "9MERI",
    "Ilka Brandvold": "COPLN",
    "Teodor Quill": "QHLOG",
    "Yara Nightwell": "9MERI",
    "Bram Oskarsen": "COPLN",
    "Lene Marchetti": "QHLOG",
    "Kasimir Rook": "9MERI",
    "Nadia Pellgrove": "QHLOG",
}
# user, days of the policy, notified days ago, last login days ago
PINGS = [
    ("Oren Valdrik", 30, 1, 31),
    ("Suvi Halloran", 30, 2, 32),
    ("Dax Ferrowin", 90, 4, 94),
    ("Ilka Brandvold", 30, 6, 36),
    ("Dax Ferrowin", 30, 64, 94),
    ("Teodor Quill", 30, 9, 39),
    ("Yara Nightwell", 30, 15, 45),
    ("Bram Oskarsen", 30, 21, 51),
]
# user, submitted days ago, starts in days, ends in days, description
REQUESTS = [
    ("Lene Marchetti", 1, 3, 17, "Skiing with the family, no computer"),
    (
        "Kasimir Rook",
        3,
        5,
        47,
        "Moving to a new city, no internet until the line is connected",
    ),
    ("Nadia Pellgrove", 0, 10, 24, "Exams at university"),
    ("Yara Nightwell", 2, 1, None, "Deployed abroad, return date not known yet"),
    (MANAGER, 0, 14, 28, "Vacation"),
    (MANAGER, 5, 60, 67, "Business trip"),
]
REQUEST_TO_DENY = "Lene Marchetti"


def create_users():
    """Create all users and return them by name."""
    corporations = {
        ticker: EveCorporationInfoFactory(
            corporation_name=name, corporation_ticker=ticker
        )
        for ticker, name in CORPORATIONS.items()
    }
    users = {}
    for num, (name, ticker) in enumerate({MANAGER: "COPLN", **MEMBERS}.items()):
        character = EveCharacterFactory(
            character_id=FIRST_CHARACTER_ID + num * CHARACTER_ID_STEP,
            character_name=name,
            corporation=corporations[ticker],
        )
        factory = (
            UserMainManagerFactory if name == MANAGER else UserMainRequestorFactory
        )
        first_name, last_name = name.split(" ")
        users[name] = factory(
            username=name.replace(" ", "_"),
            first_name=first_name,
            last_name=last_name,
            main_character__character=character,
        )
    return users


def create_pings(users):
    """Create the entries of the Inactive Users page."""
    policies = {
        days: InactivityPingConfig.objects.create(
            name=f"Members {days} days",
            days=days,
            text=f"You have been inactive for more than {days} days.",
        )
        for days in (30, 90)
    }
    for name, days, notified, last_login in PINGS:
        ping = InactivityPing.objects.create(
            config=policies[days],
            user=users[name],
            last_login_at=now() - dt.timedelta(days=last_login, hours=3),
        )
        # timestamp is set automatically, so it needs an update
        InactivityPing.objects.filter(pk=ping.pk).update(
            timestamp=now() - dt.timedelta(days=notified, hours=2)
        )


def create_requests(users):
    """Create the pending leave requests."""
    today = localdate()
    for name, submitted, start, end, notes in REQUESTS:
        LeaveOfAbsence.objects.create(
            user=users[name],
            created_at=now() - dt.timedelta(days=submitted, hours=5),
            start=today + dt.timedelta(days=start),
            end=None if end is None else today + dt.timedelta(days=end),
            notes=notes,
        )


all_users = create_users()
create_pings(all_users)
create_requests(all_users)
to_deny = LeaveOfAbsence.objects.get(user=all_users[REQUEST_TO_DENY])
save_session(all_users[MANAGER], deny=to_deny.pk)
