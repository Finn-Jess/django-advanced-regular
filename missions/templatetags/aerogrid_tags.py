from django import template

register = template.Library()


@register.filter(name='grams_to_kg')
def grams_to_kg(value):
    try:
        return f'{float(value) / 1000:.2f} kg'
    except (TypeError, ValueError):
        return '0.00 kg'


@register.filter(name='status_badge')
def status_badge(status_value):
    mapping = {
        'READY': 'bg-success',
        'COMPLETED': 'bg-success',
        'RESOLVED': 'bg-success',
        'DEPLOYED': 'bg-primary',
        'IN_PROGRESS': 'bg-primary',
        'PLANNED': 'bg-info text-dark',
        'PROCESSING': 'bg-warning text-dark',
        'OPEN': 'bg-danger',
        'MAINTENANCE': 'bg-warning text-dark',
        'RETIRED': 'bg-secondary',
    }
    return mapping.get(str(status_value).upper(), 'bg-secondary')


@register.simple_tag
def payload_utilization_pct(current_grams, max_grams):
    try:
        if not max_grams:
            return 0
        return min(100, round((float(current_grams) / float(max_grams)) * 100))
    except (TypeError, ValueError):
        return 0