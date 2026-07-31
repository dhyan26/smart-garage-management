from datetime import datetime

def format_currency(value):
    if value is None:
        return "₹0.00"
    try:
        return f"₹{float(value):,.2f}"
    except (ValueError, TypeError):
        return "₹0.00"

def format_date(dt, fmt="%b %d, %Y"):
    if not dt:
        return "-"
    if isinstance(dt, str):
        try:
            dt = datetime.strptime(dt, "%Y-%m-%d %H:%M:%S")
        except ValueError:
            return dt
    return dt.strftime(fmt)

def format_datetime(dt, fmt="%b %d, %Y %I:%M %p"):
    if not dt:
        return "-"
    if isinstance(dt, str):
        try:
            dt = datetime.strptime(dt, "%Y-%m-%d %H:%M:%S")
        except ValueError:
            return dt
    return dt.strftime(fmt)

def status_badge_class(status):
    status = (status or "").lower().replace(" ", "_")
    mapping = {
        'pending': 'badge-warning',
        'in_progress': 'badge-info',
        'ready': 'badge-primary',
        'completed': 'badge-success',
        'cancelled': 'badge-danger',
        'paid': 'badge-success',
        'unpaid': 'badge-danger',
        'partial': 'badge-warning',
        'available': 'badge-success',
        'busy': 'badge-danger',
        'on_leave': 'badge-secondary',
    }
    return mapping.get(status, 'badge-secondary')
