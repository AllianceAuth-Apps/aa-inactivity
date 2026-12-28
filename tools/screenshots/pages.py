"""Pages for the aa-inactivity screenshots."""

import datetime as dt


def _fill_request(page):
    page.fill("#id_notes", "Vacation without a computer")
    for field, days in (("#id_start", 35), ("#id_end", 49)):
        # set directly, as typing opens the date picker
        value = str(dt.date.today() + dt.timedelta(days=days))  # noqa: DTZ011
        page.evaluate(
            "([f, v]) => {document.querySelector(f).value = v}", [field, value]
        )


def _fill_reason(page):
    page.fill(
        "#id_reason", "Please enter the correct end date and submit a new request"
    )


def get_pages(session):
    """Return name, path and optional prepare function for each screenshot."""
    return [
        ("inactive_users", "/inactivity/inactive_users", None),
        ("manage_requests", "/inactivity/manage_requests", None),
        ("my_requests", "/inactivity/my_requests", None),
        ("create_request", "/inactivity/loa_requests/create", _fill_request),
        (
            "deny_request",
            f"/inactivity/loa_requests/{session['deny']}/reject",
            _fill_reason,
        ),
    ]
