from django import template

register = template.Library()

@register.filter(name='add_class')
def add_class(field, css):
    try:
        existing_classes = field.field.widget.attrs.get('class', '')
        new_classes = f'{existing_classes} {css}'.strip()
        return field.as_widget(attrs={"class": new_classes})
    except AttributeError:
        # If field is already a string (rendered), just return it
        return field