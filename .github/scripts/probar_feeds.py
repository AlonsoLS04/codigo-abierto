"""Spike temporal: cuántas entradas trae cada feed candidato y el primer titular."""
import feedparser
G = "https://news.google.com/rss/search?hl=es-419&gl={gl}&ceid={gl}:es-419&q="
Q = "(%22inteligencia+artificial%22+OR+IA)+(empresa+OR+banco+OR+implementa+OR+startup)+when:7d"
CANDIDATOS = {
    "GoogleNews PE": G.format(gl="PE") + Q,
    "GoogleNews EC": G.format(gl="EC") + Q,
    "GoogleNews CO": G.format(gl="CO") + Q,
    "GoogleNews CL": G.format(gl="CL") + Q,
    "GoogleNews MX": G.format(gl="MX") + Q,
    "GoogleNews AR": G.format(gl="AR") + Q,
    "Gestión tecnología": "https://gestion.pe/arc/outboundfeeds/rss/category/tecnologia/?outputType=xml",
    "El Comercio tecnología": "https://elcomercio.pe/arc/outboundfeeds/rss/category/tecnologia/?outputType=xml",
    "Forbes Perú": "https://forbes.pe/feed",
    "Mercado Negro (PE)": "https://www.mercadonegro.pe/feed/",
    "Semana Económica": "https://semanaeconomica.com/feed",
    "Bloomberg Línea tecnología": "https://www.bloomberglinea.com/arc/outboundfeeds/rss/category/tecnologia/?outputType=xml",
    "América Economía": "https://www.americaeconomia.com/rss.xml",
    "Computer Weekly ES": "https://www.computerweekly.com/es/rss/Noticias.xml",
    "DPL News": "https://dplnews.com/feed/",
    "iupana (fintech)": "https://iupana.com/feed/",
    "Ecosistema Startup": "https://ecosistemastartup.com/feed/",
    "LatamList": "https://latamlist.com/feed/",
    "Primicias (EC)": "https://www.primicias.ec/feed/",
    "iProUP (AR)": "https://www.iproup.com/rss",
    "Expansión MX tecnología": "https://expansion.mx/rss/tecnologia",
    "Portafolio (CO)": "https://www.portafolio.co/rss/innovacion",
    "Xataka México": "https://www.xataka.com.mx/feedburner.xml",
    "Infobae tecno": "https://www.infobae.com/arc/outboundfeeds/rss/category/tecno/?outputType=xml",
}
for nombre, url in CANDIDATOS.items():
    try:
        f = feedparser.parse(url, agent="Mozilla/5.0 (CodigoAbierto feed check)")
        n = len(f.entries)
        tit = [e.get("title", "")[:90] for e in f.entries[:3]]
        print(f"## {n:3} | {nombre}")
        for t in tit:
            print(f"     - {t}")
    except Exception as ex:
        print(f"## ERR | {nombre} | {ex}")
