"""Site que recusa o requests (403) é lido pelo navegador de reserva; caminho adivinhado não abre navegador."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from prospector.enrich.site import ColetorSite, PaginaSite

HTML = '<a href="/contato">Contato</a> fale@exemplo.com.br'


class Resp:
    status_code, headers, text, encoding = 403, {"Content-Type": "text/html"}, "Forbidden", "utf-8"

    def __init__(self, url):
        self.url = url


c = ColetorSite()
c._pode = lambda url: True
c.sessao.get = lambda url, **kw: Resp(url)
abertas = []


def navegador(url):
    abertas.append(url)
    return PaginaSite(url, url, 200, HTML, 1)


c._get_navegador = navegador
col = c.coletar("exemplo.com.br")

assert col.principal.status == 200 and "fale@exemplo.com.br" in col.emails, "403 tem que cair no navegador"
assert abertas == ["https://exemplo.com.br", "https://exemplo.com.br/contato"], abertas

c.navegador_reserva = False
abertas.clear()
assert c.coletar("exemplo.com.br").principal.status == 403 and not abertas, "desligado, não abre navegador"
print("ok")
