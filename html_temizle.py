import re

def html_temizle(metin):
    # HTML taglarını kaldır
    metin = re.sub(r'<[^>]+>', '', metin)
    # HTML karakterlerini düzelt
    metin = metin.replace('&nbsp;', ' ')
    metin = metin.replace('&amp;', '&')
    metin = metin.replace('&lt;', '<')
    metin = metin.replace('&gt;', '>')
    metin = metin.replace('&quot;', '"')
    metin = metin.replace('&#39;', "'")
    # Fazla boşlukları temizle
    metin = re.sub(r'\s+', ' ', metin).strip()
    return metin
