import re
def is_valid_url(url):
    return bool(url and url.startswith(('http://', 'https://')))
