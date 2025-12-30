from django import template

register = template.Library()


@register.filter
def get_item(dictionary, key):
    """Template filter pour récupérer un élément d'un dictionnaire"""
    if dictionary is None:
        return ''
    return dictionary.get(key, '')


@register.filter
def split(value, delimiter):
    """Template filter pour diviser une chaîne"""
    if value:
        return value.split(delimiter)
    return []


@register.filter
def trim(value):
    """Template filter pour supprimer les espaces en début et fin"""
    if value:
        return str(value).strip()
    return ''


@register.filter
def get_index(value, index):
    """Template filter pour récupérer un élément d'une liste par index"""
    try:
        if isinstance(value, (list, tuple)):
            return value[int(index)]
    except (IndexError, ValueError, TypeError):
        pass
    return ''

