import re


def fix(t):
    """Repair accents some guide sites send broken: UTF-8 bytes read as Latin-1 ("CÃ³digo" for "Código"),
    or with the first byte lost ("esp�­ritu"). Each broken pair is repaired on its own, since a title can
    mix correct and broken accents."""
    t = re.sub('�([\u0080-¿])', lambda m: bytes([0xC3, ord(m.group(1))]).decode('utf-8', 'replace'), t).replace('�', '')
    t = re.sub('[ÂÃ][\u0080-¿]', lambda m: m.group(0).encode('latin-1').decode('utf-8', 'replace'), t)
    return re.sub(r'\s+', ' ', t).strip(' -')
