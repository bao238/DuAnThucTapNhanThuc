from django import template
from django.utils.safestring import mark_safe

register = template.Library()

@register.filter(name='add_class')
def add_class(field, css_class):
    """
    Add a CSS class to a Django form field
    Usage: {{ form.field|add_class:"form-control" }}
    """
    return field.as_widget(attrs={"class": css_class})

@register.filter(name='split')
def split(value, arg):
    """
    Split a string by the given argument
    Usage: {{ "string"|split:"delimiter" }}
    """
    return value.split(arg)

@register.filter(name='mul')
def mul(value, arg):
    """
    Multiply a value by the given argument
    Usage: {{ value|mul:5 }}
    """
    return float(value) * float(arg)
