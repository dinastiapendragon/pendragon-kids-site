# GERADOR DO SITE pendragonkids.com
#
# Por que um gerador e não treze arquivos escritos à mão: as páginas de herói
# são a mesma página com dados diferentes. Escrever à mão garante que uma delas
# vai ficar desatualizada — e são justamente elas o destino dos pins.
#
# O que o site resolve:
#   1. /free/ pede o e-mail de um responsável (MailerLite, double opt-in) e só
#      então o e-mail de confirmação entrega as páginas para colorir;
#   2. cada herói ganha a SUA página        -> os pins do Pinterest passam a
#      ter destino específico (pin nunca aponta para a home);
#   3. deixa de depender de Amazon e Instagram, que são terra alugada.
#
# REGRAS DURAS:
#   - toda a comunicação é dirigida ao ADULTO, nunca à criança;
#   - nenhum campo pede nome, idade, foto ou escola de menor;
#   - a inscrição é o formulário incorporado do MailerLite (conta 2895956,
#     formulário ujrnw4). O fluxo antigo do beehiiv saiu.
#
# Os PDFs ficam em /free/dl/<token>/ — caminho longo, fora do sitemap e com
# noindex. O token NÃO pode mudar: os e-mails do MailerLite apontam para ele.
import hashlib
import pathlib
import shutil

from PIL import Image, ImageDraw, ImageFont

RAIZ = pathlib.Path(__file__).resolve().parent
PROJETO = RAIZ.parent
FICHAS = PROJETO / "characters" / "source"
PACK = PROJETO / "LEAD_MAGNET"
SAIDA = RAIZ / "public"
FONTE_PDFS = RAIZ / "fonte" / "pdfs"
IMG_REPO = SAIDA / "img"

SITE = "https://pendragonkids.com"
AMAZON = "https://www.amazon.com/dp/B0HMPMJLKF"
INSTAGRAM = "https://www.instagram.com/pendragonkids/"
TIKTOK = "https://www.tiktok.com/@pendragonkids"
YOUTUBE = "https://www.youtube.com/@PendragonKids"
GRUPO_FB = "https://www.facebook.com/groups/1809831846819777"
EMAIL = "hello@pendragonkids.com"

# MailerLite — formulário incorporado "Free Coloring Page".
ML_ACCOUNT = "2895956"
ML_FORM = "ujrnw4"

# Token estável (32 caracteres). Trocar isto quebra os links dos e-mails.
DL_TOKEN = "M0YsUwlXXmZtoJTOsEu0IZo2VwkTKsvN"
DL_DIR = f"free/dl/{DL_TOKEN}"
PDFS = (
    ("arthur-coloring-page.pdf", "Arthur"),
    ("merlin-coloring-page.pdf", "Merlin"),
    ("aine-coloring-page.pdf", "Aine"),
)

# Cânone fixado. NÃO inventar traço novo.
HEROIS = [
    ("percival", "Percival", 8,
     "The forest boy. He walks barefoot, carries a wooden staff, and a badger "
     "follows him everywhere.", "his badger", True),
    ("aine", "Aine", 9,
     "She comes from the sea coast. Her harp goes where she goes, and a spiral "
     "shell hangs at her throat.", "her harp", True),
    ("arthur", "Arthur", 10,
     "The boy with the wooden sword. A short red cloak, a bronze dragon brooch, "
     "and a grin that starts trouble.", "the dragon brooch", True),
    ("kay", "Kay", 11,
     "The older brother. Lean, quick, impatient — and the first one to stand in "
     "front of you when something goes wrong.", "his practice sword", False),
    ("lancelot", "Lancelot", 12,
     "He arrived from far away and already fights better than anyone. A white "
     "swan on his chest and a grin he cannot hide.", "the white swan", False),
    ("bors", "Bors", 12,
     "The strongest of them all. Calm, steady, and the one who lifts what "
     "nobody else can.", "his square shield", True),
    ("gawain", "Gawain", 13,
     "The tallest and the loudest laugh. He carries a round shield with a sun "
     "painted on it.", "the sun shield", False),
    ("bedivere", "Bedivere", 13,
     "The quiet one. He stands very straight, holds a sheathed sword he never "
     "draws, and watches the door.", "the sword he never draws", False),
    ("merlin", "Merlin", None,
     "The old wizard. Long white beard, a pointed hat that flops at the tip, "
     "and a bowl of herbs at his belt.", "his gnarled staff", True),
]

# Qual folha avulsa cada herói oferece (só as que JÁ são do pacote gratuito)
FOLHA_AVULSA = {
    "arthur": "pack_01_color_arthur.png",
    "merlin": "pack_02_color_merlin.png",
    "aine": "pack_03_color_aine.png",
    "bors": "pack_04_color_bors.png",
    "percival": "pack_05_color_percival.png",
}

# Páginas enviadas por e-mail depois da confirmação.
FOLHA_POR_EMAIL = {"arthur", "merlin", "aine"}

CSS = """
:root{
  --azul:#1b2f6b; --azul-claro:#60b0e2; --ouro:#ffdd55; --creme:#fffaf0;
  --tinta:#23201c; --cinza:#6b6358; --borda:#e6ddc9;
}
*{box-sizing:border-box;margin:0;padding:0}
body{background:var(--creme);color:var(--tinta);
  font:16px/1.65 "Segoe UI",system-ui,-apple-system,sans-serif}
img{max-width:100%;display:block}
a{color:var(--azul)}
.envolta{max-width:1040px;margin:0 auto;padding:0 20px}

header.topo{background:var(--azul);color:#fff;padding:14px 0}
.topo .envolta{display:flex;align-items:center;justify-content:space-between;gap:16px;flex-wrap:wrap}
.marca{font-weight:800;letter-spacing:1px;color:var(--ouro);text-decoration:none;font-size:19px}
.topo nav{display:flex;gap:18px;flex-wrap:wrap}
.topo nav a{color:#fff;text-decoration:none;font-size:14px;letter-spacing:.3px}
.topo nav a:hover{color:var(--ouro)}

.heroi-capa{background:var(--azul-claro);padding:46px 0;text-align:center}
.heroi-capa h1{font-size:clamp(28px,5vw,44px);color:#fff;line-height:1.15;
  text-shadow:0 2px 0 rgba(27,47,107,.35)}
.heroi-capa p{color:#fff;font-size:17px;margin-top:12px;max-width:52ch;margin-inline:auto}

main{padding:40px 0 60px}
h2{font-size:25px;color:var(--azul);margin-bottom:14px}
h3{font-size:19px;color:var(--azul);margin-bottom:8px}
p+p{margin-top:12px}
.leve{color:var(--cinza);font-size:14.5px}
.pt{color:var(--cinza);font-size:15px}

.botao{display:inline-block;margin-top:18px;padding:15px 30px;border-radius:999px;
  background:var(--ouro);color:var(--azul);font-weight:800;text-decoration:none;
  border:3px solid var(--azul);font-size:16px}
.botao:hover{background:#fff}
.botao--calmo{background:#fff}

.grade{display:grid;gap:22px;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));margin-top:24px}
.cartao{border:2px solid var(--borda);border-radius:16px;background:#fff;padding:14px;
  text-align:center;text-decoration:none;color:inherit}
.cartao:hover{border-color:var(--azul-claro)}
.cartao img{border-radius:10px;margin-bottom:10px}
.cartao b{display:block;color:var(--azul);font-size:18px}
.cartao span{font-size:13px;color:var(--cinza)}

.duas{display:grid;gap:34px;grid-template-columns:1fr;align-items:start}
@media(min-width:760px){.duas{grid-template-columns:1fr 1fr}}
.moldura{border:2px solid var(--borda);border-radius:16px;background:#fff;padding:12px}
.previa{position:relative}
.previa figcaption{margin-top:10px;font-size:13.5px;color:var(--cinza);text-align:center}

.aviso{margin-top:34px;border-left:4px solid var(--azul-claro);background:#fff;
  padding:14px 18px;border-radius:0 12px 12px 0;font-size:14.5px;color:var(--cinza)}

.ml-caixa{margin-top:20px;border:2px solid var(--borda);border-radius:16px;
  background:#fff;padding:12px 12px 8px}
.ml-caixa .ml-embedded{min-height:120px}
.privacidade-junto{margin-top:12px;font-size:14.5px}

.tres{display:grid;gap:20px;grid-template-columns:1fr;margin-top:24px}
@media(min-width:720px){.tres{grid-template-columns:repeat(3,1fr)}}
.tres article{border:2px solid var(--borda);border-radius:16px;background:#fff;padding:20px}
.icone{display:inline-grid;place-items:center;width:46px;height:46px;border-radius:12px;
  font-size:22px;margin-bottom:10px}
.icone.azul{background:#dceeff}.icone.ouro{background:#fff1b8}.icone.rosa{background:#ffe3ec}

.episodio{border:2px solid var(--borda);border-radius:16px;background:#fff;padding:18px 20px;margin-top:16px}
.episodio b{color:var(--azul);font-size:18px;display:block}
.episodio span{font-size:13.5px;color:var(--cinza)}

.politica h2{margin-top:34px}
.politica h2:first-child{margin-top:0}
.politica ul{margin:10px 0 0 1.2em}
.politica li{margin-top:6px}
.politica .bloco-pt{margin-top:56px;padding-top:28px;border-top:2px solid var(--borda)}

footer{background:var(--azul);color:#cfd8ef;padding:30px 0;font-size:14px;margin-top:40px}
footer a{color:var(--ouro);text-decoration:none}
footer .envolta{display:flex;gap:20px;justify-content:space-between;flex-wrap:wrap}
footer nav{display:flex;gap:16px;flex-wrap:wrap}
"""

CARIMBO = hashlib.md5(CSS.encode("utf-8")).hexdigest()[:8]

ML_UNIVERSAL = f"""<!-- MailerLite Universal -->
<script>
    (function(w,d,e,u,f,l,n){{w[f]=w[f]||function(){{(w[f].q=w[f].q||[])
    .push(arguments);}},l=d.createElement(e),l.async=1,l.src=u,
    n=d.getElementsByTagName(e)[0],n.parentNode.insertBefore(l,n);}})
    (window,document,'script','https://assets.mailerlite.com/js/universal.js','ml');
    ml('account', '{ML_ACCOUNT}');
</script>
<!-- End MailerLite Universal -->"""


def pagina(titulo, descricao, corpo, caminho_raiz=".", capa=None,
           extra_head="", robots=None):
    nav = f"""<nav>
      <a href="{caminho_raiz}/heroes/">The Heroes</a>
      <a href="{caminho_raiz}/watch/">Stories &amp; Songs</a>
      <a href="{caminho_raiz}/free/">Free Pages</a>
      <a href="{caminho_raiz}/book/">The Book</a>
      <a href="{caminho_raiz}/parents/">For Parents</a>
    </nav>"""
    bloco_capa = ""
    if capa:
        bloco_capa = f"""<section class="heroi-capa"><div class="envolta">
      <h1>{capa[0]}</h1><p>{capa[1]}</p></div></section>"""
    bloco_robots = f'<meta name="robots" content="{robots}">\n' if robots else ""
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{titulo}</title>
<meta name="description" content="{descricao}">
{bloco_robots}<meta property="og:type" content="website">
<meta property="og:site_name" content="Pendragon Kids">
<meta property="og:title" content="{titulo}">
<meta property="og:description" content="{descricao}">
<link rel="stylesheet" href="{caminho_raiz}/style.css?v={CARIMBO}">
{extra_head}</head>
<body>
<header class="topo"><div class="envolta">
  <a class="marca" href="{caminho_raiz}/">PENDRAGON KIDS</a>
  {nav}
</div></header>
{bloco_capa}
<main><div class="envolta">
{corpo}
</div></main>
<footer><div class="envolta">
  <div>
    <b style="color:#fff">Pendragon Kids</b><br>
    Coloring pages and little heroes, by Pete Michael.<br>
    <span style="font-size:12.5px">Everything here is made for a grown-up and a child to enjoy together.</span>
  </div>
  <nav>
    <a href="{caminho_raiz}/parents/">For Parents</a>
    <a href="{caminho_raiz}/privacy/">Privacy Policy</a>
    <a href="{INSTAGRAM}">Instagram</a>
    <a href="{TIKTOK}">TikTok</a>
    <a href="{YOUTUBE}">YouTube</a>
    <a href="{GRUPO_FB}">Facebook Group</a>
  </nav>
</div></footer>
</body>
</html>
"""


def escrever(caminho_relativo, html):
    destino = SAIDA / caminho_relativo
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(html, encoding="utf-8")


def miniatura(origem, destino, largura=520):
    im = Image.open(origem).convert("RGB")
    if im.width > largura:
        im = im.resize((largura, round(im.height * largura / im.width)), Image.LANCZOS)
    destino.parent.mkdir(parents=True, exist_ok=True)
    im.save(destino, quality=88)


def _fonte(tamanho):
    for caminho in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "C:/Windows/Fonts/arialbd.ttf",
    ):
        if pathlib.Path(caminho).exists():
            return ImageFont.truetype(caminho, tamanho)
    return ImageFont.load_default()


def previa_marcada(origem, destino, largura=520):
    """Miniatura de baixa resolução com marca d'água — não serve para imprimir."""
    im = Image.open(origem).convert("RGB")
    if im.width > largura:
        im = im.resize((largura, round(im.height * largura / im.width)), Image.LANCZOS)
    fonte = _fonte(max(28, im.width // 10))
    # Faixa diagonal: a prévia continua reconhecível e não serve de folha.
    faixa = Image.new("RGBA", (im.width * 2, im.height * 2), (0, 0, 0, 0))
    faixa_draw = ImageDraw.Draw(faixa)
    passo = max(78, im.height // 7)
    for y in range(0, faixa.height, passo):
        faixa_draw.text((40, y), "   PREVIEW     PREVIEW     PREVIEW", font=fonte,
                        fill=(27, 47, 107, 88))
    faixa = faixa.rotate(28, expand=False, resample=Image.BICUBIC)
    esquerda = (faixa.width - im.width) // 2
    topo = (faixa.height - im.height) // 2
    overlay = faixa.crop((esquerda, topo, esquerda + im.width, topo + im.height))
    marcada = Image.alpha_composite(im.convert("RGBA"), overlay).convert("RGB")
    destino.parent.mkdir(parents=True, exist_ok=True)
    marcada.save(destino, quality=72)


def _primeiro_existente(*caminhos):
    for c in caminhos:
        if c and pathlib.Path(c).exists():
            return pathlib.Path(c)
    return None


def preparar_imagens():
    IMG_REPO.mkdir(parents=True, exist_ok=True)
    if FICHAS.exists():
        for chave, *_ in HEROIS:
            ficha = FICHAS / f"{chave}-ficha-v1.png"
            if not ficha.exists():
                continue
            im = Image.open(ficha).convert("RGB")
            recorte = im.crop((0, 0, im.width // 3, int(im.height * 0.62)))
            destino = IMG_REPO / f"{chave}.jpg"
            recorte.thumbnail((520, 520), Image.LANCZOS)
            recorte.save(destino, quality=88)
    if PACK.exists():
        pngs = PACK / "paginas_png"
        for chave, arquivo in FOLHA_AVULSA.items():
            origem = pngs / arquivo
            if origem.exists():
                miniatura(origem, IMG_REPO / f"color-{chave}.jpg", 520)
        capa = pngs / "pack_00_cover.png"
        if capa.exists():
            miniatura(capa, IMG_REPO / "pack.jpg", 560)

    arthur_pdf = FONTE_PDFS / "arthur-coloring-page.pdf"
    origem_previa = _primeiro_existente(
        IMG_REPO / "color-arthur.jpg",
        arthur_pdf,
    )
    if arthur_pdf.exists():
        # Prefere a arte do PDF novo, extraída como PNG temporário ao lado.
        try:
            from pypdf import PdfReader
            leitor = PdfReader(str(arthur_pdf))
            imagens = list(leitor.pages[0].images)
            if imagens:
                tmp = SAIDA / "img" / "_arthur-fonte.png"
                imagens[0].image.save(tmp)
                origem_previa = tmp
        except Exception:
            origem_previa = _primeiro_existente(IMG_REPO / "color-arthur.jpg")
    if origem_previa is None:
        raise SystemExit("Não achei a arte do Arthur para a prévia de /free/.")
    previa_marcada(origem_previa, IMG_REPO / "preview-arthur.jpg", 480)
    tmp = SAIDA / "img" / "_arthur-fonte.png"
    if tmp.exists():
        tmp.unlink()

    faltando = [IMG_REPO / f"{c}.jpg" for c, *_ in HEROIS if not (IMG_REPO / f"{c}.jpg").exists()]
    if faltando:
        raise SystemExit("Faltam retratos em public/img: " + ", ".join(p.name for p in faltando))


def copiar_pdfs():
    destino = SAIDA / DL_DIR
    destino.mkdir(parents=True, exist_ok=True)
    for nome, _ in PDFS:
        origem = FONTE_PDFS / nome
        if not origem.exists():
            raise SystemExit(f"PDF de origem ausente: {origem}")
        shutil.copy(origem, destino / nome)
    # Pasta de download: sem índice útil, e com noindex se alguém chegar aqui.
    escrever(f"{DL_DIR}/index.html", pagina(
        "Download — Pendragon Kids",
        "This download link is sent by email after a parent or guardian confirms.",
        """<h2>This page is sent by email</h2>
<p>The printable coloring pages go to a parent or guardian after they confirm
their email. Please use the buttons in that message.</p>
<p class="pt">As páginas para colorir seguem por e-mail depois que o responsável
confirma o cadastro. Use os botões dessa mensagem.</p>
<p style="margin-top:22px"><a class="botao" href="/free/">Go to the free pages</a></p>
""",
        caminho_raiz="/",
        robots="noindex, nofollow, noarchive",
        capa=("Email download",
              "Printable pages are delivered after a grown-up confirms.")))


def limpar_publico_antigo():
    antigo = SAIDA / "downloads"
    if antigo.exists():
        shutil.rmtree(antigo)
    js = SAIDA / "js"
    if js.exists():
        shutil.rmtree(js)
    # PDFs de um token antigo, se o token um dia mudar por engano, não ficam
    # servidos ao lado do atual.
    dl = SAIDA / "free" / "dl"
    if dl.exists():
        for pasta in dl.iterdir():
            if pasta.is_dir() and pasta.name != DL_TOKEN:
                shutil.rmtree(pasta)


def escrever_controles():
    (SAIDA / "_headers").write_text(
        """/free/dl/*
  X-Robots-Tag: noindex, nofollow, noarchive
  Cache-Control: private, max-age=0, must-revalidate

/downloads/*
  X-Robots-Tag: noindex, nofollow
""",
        encoding="utf-8",
    )
    (SAIDA / "_redirects").write_text(
        """/downloads /free/ 302
/downloads/* /free/ 302
/subscribe /free/ 302
/subscribe/ /free/ 302
""",
        encoding="utf-8",
    )
    (SAIDA / "robots.txt").write_text(
        f"""User-agent: *
Allow: /
Disallow: /free/dl/
Disallow: /downloads/

Sitemap: {SITE}/sitemap.xml
""",
        encoding="utf-8",
    )


def escrever_sitemap(paginas):
    urls = []
    for rel in paginas:
        if rel.startswith("free/dl/"):
            continue
        if rel == "index.html":
            loc = f"{SITE}/"
        elif rel.endswith("/index.html"):
            loc = f"{SITE}/{rel[:-len('index.html')]}"
        else:
            loc = f"{SITE}/{rel}"
        urls.append(f"  <url><loc>{loc}</loc></url>")
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(urls)
        + "\n</urlset>\n"
    )
    (SAIDA / "sitemap.xml").write_text(xml, encoding="utf-8")


def construir():
    SAIDA.mkdir(parents=True, exist_ok=True)
    for antigo in list(SAIDA.rglob("*.html")):
        try:
            antigo.unlink()
        except PermissionError:
            pass
    limpar_publico_antigo()
    (SAIDA / "style.css").write_text(CSS, encoding="utf-8")
    preparar_imagens()
    copiar_pdfs()
    escrever_controles()

    cartoes = "\n".join(
        f'<a class="cartao" href="/heroes/{c}/"><img src="/img/{c}.jpg" alt="{n}">'
        f'<b>{n}</b><span>{"age " + str(i) if i else "the old wizard"}</span></a>'
        for c, n, i, *_ in HEROIS)

    escrever("index.html", pagina(
        "Pendragon Kids — free coloring pages and little heroes",
        "Nine little heroes of Camelot, free coloring pages for parents, and a "
        "coloring book for children aged 4 to 8.",
        f"""<div class="duas">
  <div>
    <h2>Start with a free coloring page</h2>
    <p>Parents and guardians can ask for printable Camp Camelot pages by email.
    Arthur, Merlin and Aine — thick lines, wide spaces, made for a grown-up
    and a child to sit down with together.</p>
    <p class="pt">Pais e responsáveis podem pedir as páginas por e-mail.
    Nada é pedido à criança.</p>
    <a class="botao" href="/free/">Get the free coloring pages</a>
  </div>
  <div class="moldura previa"><img src="/img/preview-arthur.jpg" alt="Preview of the Arthur coloring page"></div>
</div>

<h2 style="margin-top:50px">Stories made for wonder, kindness and creativity</h2>
<div class="tres">
  <article><span class="icone azul">&#9876;</span><h3>Little adventures</h3>
    <p>Short, joyful stories with clear beginnings, surprises and happy endings.</p></article>
  <article><span class="icone ouro">&#9998;</span><h3>Make and imagine</h3>
    <p>Colouring pages and simple activities that turn watching into creating.</p></article>
  <article><span class="icone rosa">&#9825;</span><h3>Big feelings</h3>
    <p>Gentle moments about friendship, courage, patience and helping one another.</p></article>
</div>
<p style="margin-top:18px"><a href="/watch/">Watch the stories and sing along &#8594;</a></p>

<h2 style="margin-top:50px">Meet the nine</h2>
<p>Every one of them has a page of their own. Parents can ask for the free
colouring pages by email.</p>
<div class="grade">{cartoes}</div>

<div class="aviso">
  <b>For grown-ups.</b> Pendragon Kids is written and drawn for parents,
  carers and teachers to share with children aged about 4 to 8. We never ask
  children for anything — see <a href="/parents/">For Parents</a> and the
  <a href="/privacy/">Privacy Policy</a>.
</div>
""",
        capa=("Nine little heroes of Camelot",
              "Free colouring pages, little stories, and a coloring book "
              "for children aged 4 to 8.")))

    for chave, nome, idade, descricao, marca, _ in HEROIS:
        tem_folha = chave in FOLHA_AVULSA
        if tem_folha:
            extra = ""
            if chave in FOLHA_POR_EMAIL:
                extra = (f"<p class=\"leve\" style=\"margin-top:16px\">After you "
                         f"confirm your email, we send the {nome} page with "
                         f"Merlin and Aine.</p>" if chave == "arthur" else
                         f"<p class=\"leve\" style=\"margin-top:16px\">The {nome} "
                         f"page is one of the three printables sent after a "
                         f"parent or guardian confirms.</p>")
            else:
                extra = ("<p class=\"leve\" style=\"margin-top:16px\">The free "
                         "email currently includes Arthur, Merlin and Aine. "
                         "More pages may follow for grown-ups on the list.</p>")
            oferta = f"""<div class="duas">
  <div class="moldura"><img src="/img/color-{chave}.jpg" alt="Preview of the {nome} colouring page"></div>
  <div>
    <h2>Free {nome} colouring page</h2>
    <p>One page, ready to print at home. Thick lines and wide open spaces, drawn
    for small hands that are still learning to stay inside them.</p>
    <p>Parents and guardians (18+) can ask for the printable pages by email.
    We never ask a child for an address.</p>
    <a class="botao" href="/free/">Get the free pages by email</a>
    {extra}
  </div>
</div>"""
        else:
            oferta = f"""<h2>Colour {nome}</h2>
<p>{nome} is in the colouring book. Parents and guardians can start with the
<a href="/free/">free coloring pages</a> sent by email.</p>
<a class="botao" href="/free/">Get the free coloring pages</a>"""

        escrever(f"heroes/{chave}/index.html", pagina(
            f"{nome} — Pendragon Kids",
            f"{descricao} Colouring pages for children aged 4 to 8, requested by a grown-up.",
            f"""<div class="duas">
  <div class="moldura"><img src="/img/{chave}.jpg" alt="{nome}"></div>
  <div>
    <h2>Who {nome} is</h2>
    <p>{descricao}</p>
    <p class="leve">Look for <b>{marca}</b> — it is in every picture of {nome}.</p>
    <p class="leve">{"Age " + str(idade) if idade else "The oldest of them all"}.</p>
  </div>
</div>

<div style="margin-top:44px">{oferta}</div>

<p style="margin-top:40px"><a href="/heroes/">← all nine heroes</a></p>
""",
            caminho_raiz="../..",
            capa=(nome, descricao)))

    escrever("heroes/index.html", pagina(
        "The nine heroes — Pendragon Kids",
        "Arthur, Kay, Aine, Percival, Lancelot, Bors, Gawain, Bedivere and "
        "Merlin — with colouring pages for parents to print.",
        f"""<h2>Nine heroes, nine pages</h2>
<p>Each one has a page of their own. Parents and guardians can ask for the
free colouring pages by email.</p>
<div class="grade">{cartoes}</div>""",
        caminho_raiz="..",
        capa=("The nine heroes of Camelot",
              "Click a hero to meet them — and to ask for a colouring page.")))

    escrever("free/index.html", pagina(
        "Free Camp Camelot coloring pages — Pendragon Kids",
        "Parents and guardians (18+) can request free printable Arthur, Merlin "
        "and Aine coloring pages by email. We never collect information from children.",
        f"""<div class="duas">
  <div class="moldura previa">
    <figure>
      <img src="/img/preview-arthur.jpg" alt="Watermarked preview of the Arthur coloring page">
      <figcaption>Preview only — the printable file is sent by email.<br>
      Só a prévia — o arquivo para imprimir segue por e-mail.</figcaption>
    </figure>
  </div>
  <div>
    <h2>Free coloring pages for parents and guardians</h2>
    <p class="pt">Páginas grátis para colorir, para pais e responsáveis.</p>
    <p>Enter a grown-up email and we will send printable Camp Camelot pages
    of Arthur, Merlin and Aine. Please confirm the message we send — that
    second step is how we know the address belongs to you.</p>
    <p class="pt">Informe o e-mail de um adulto. Enviaremos as páginas do
    Arthur, do Merlin e da Aine depois da confirmação. Este pedido é só
    para maiores de 18 anos.</p>
    <p>We ask only for a parent or guardian email, and an optional first name.
    We never ask a child for a name, age, photo, school or any other detail.</p>
    <p class="pt">Pedimos apenas o e-mail do responsável e, se quiser, o
    primeiro nome. Não coletamos nenhum dado de crianças.</p>
  </div>
</div>

<h2 style="margin-top:50px">Send the pages to a grown-up</h2>
<p>For parents and guardians aged 18 or over. After you confirm, check your
inbox for the download buttons.</p>
<p class="pt">Para pais e responsáveis com 18 anos ou mais. Depois de
confirmar, confira a caixa de entrada: o e-mail traz os botões de download.</p>

<div class="ml-caixa">
  <div class="ml-embedded" data-form="{ML_FORM}"></div>
</div>
<p class="privacidade-junto">By signing up you agree to our
<a href="/privacy/">Privacy Policy / Política de Privacidade</a>.
You can unsubscribe from any email.
<br>Ao se cadastrar, você concorda com a
<a href="/privacy/">Política de Privacidade</a>.
Dá para sair da lista em qualquer e-mail.</p>

<div class="aviso">
  <b>A note for grown-ups.</b> This form is for adults. We never ask a
  child for their name, age, photo or school. See
  <a href="/parents/">For Parents</a> and the
  <a href="/privacy/">Privacy Policy</a>.
</div>
""",
        caminho_raiz="..",
        extra_head=ML_UNIVERSAL + "\n",
        capa=("Free Camp Camelot coloring pages",
              "For parents and guardians (18+). Confirm your email and we send the printables.")))

    escrever("book/index.html", pagina(
        "The colouring book — Pendragon Kids",
        "Pendragon Kids: Camelot Heroes — 32 big pictures to colour, for "
        "children aged 4 to 8.",
        f"""<h2>Pendragon Kids: Camelot Heroes</h2>
<p><b>32 big pictures to colour.</b> The castle and a map of the kingdom, every
one of the nine heroes on a page of their own, the round table, the flag
tournament, the snowball fight, the garden animals — and the sword in the stone.</p>
<p>Thick, clean lines and wide open spaces. A blank page behind every drawing,
so crayons and markers never bleed through and any page can be torn out and put
on the wall.</p>
<p class="leve">Paperback · 8.5 × 11 in · for children aged 4 to 8. By Pete Michael.</p>
<a class="botao" href="{AMAZON}">See the book on Amazon</a>
<p style="margin-top:34px"><a href="/free/">Not sure yet? Ask for the free coloring pages →</a></p>""",
        caminho_raiz="..",
        capa=("The colouring book",
              "Thirty-two big pictures to colour, from the castle to the sword in the stone.")))

    escrever("parents/index.html", pagina(
        "For parents and educators — Pendragon Kids",
        "How Pendragon Kids works, who it is for, and our rules about children "
        "and personal data.",
        f"""<h2>Who this is for</h2>
<p>Pendragon Kids is made for <b>grown-ups to share with children</b> aged about
four to eight — parents, carers, teachers, librarians and homeschooling
families. Everything on this site is meant to be printed and coloured together.</p>

<h2 style="margin-top:38px">What we never do</h2>
<p>We do not speak to children directly, and we never ask a child for a name,
an age, a photograph, a video, a school or any other personal detail. We run no
contests or giveaways that collect information about a child.</p>
<p>The free coloring pages are sent to a parent or guardian who is 18 or older.
If you sign up, you are telling us you are a grown-up who would like colouring
pages and notes about episodes and the book. You can leave with one click,
from any email we send. Details are in the
<a href="/privacy/">Privacy Policy</a>.</p>

<h2 style="margin-top:38px">Using the pages</h2>
<p>The free pages are yours to print at home, in a classroom or in a library,
as many times as you like. Please don't sell them or pass them off as your own.</p>

<h2 style="margin-top:38px">Who makes it</h2>
<p>Pendragon Kids is written and drawn by <b>Pete Michael</b>. The nine heroes —
Arthur, Kay, Aine, Percival, Lancelot, Bors, Gawain, Bedivere and Merlin — are
our own take on the old stories of Camelot, made small and friendly.</p>

<p style="margin-top:34px"><a href="mailto:{EMAIL}">Questions? Write to {EMAIL}.</a></p>

<div class="aviso">
  <b>Nothing here is a game or an app.</b> There is no login for children, no
  chat, no account and no tracking of children. Just pages to print.
</div>
""",
        caminho_raiz="..",
        capa=("For parents and educators",
              "What Pendragon Kids is, and the rules we keep about children.")))

    escrever("privacy/index.html", pagina(
        "Privacy Policy — Pendragon Kids",
        "How Pendragon Kids handles a parent or guardian email for the free "
        "coloring pages. We do not collect personal information from children.",
        f"""<article class="politica">
<p class="leve">Effective date: 31 December 2026</p>

<h2>Who we are</h2>
<p>Pendragon Kids is a gentle bilingual children’s brand (English first,
Portuguese second) created by Pete Michael. This website is written for
parents and guardians in the United States and elsewhere. It is not directed
to children as users of the site.</p>

<h2>What we collect</h2>
<p>If you ask for the free coloring pages, we collect only:</p>
<ul>
  <li>a parent or guardian email address (required);</li>
  <li>an optional first name.</li>
</ul>
<p>The form is for adults aged 18 or over. We do not collect names, ages,
photographs, school names, locations, or any other personal information from
children under 13. Please do not send us a child’s details.</p>

<h2>How we collect it</h2>
<p>The signup form on <a href="/free/">/free/</a> is provided by MailerLite.
MailerLite uses double opt-in: after you submit the form, we send a
confirmation email. We add you to the list only after you confirm.</p>

<h2>Why we use it</h2>
<p>We use the email to:</p>
<ul>
  <li>send the free printable coloring pages;</li>
  <li>send occasional updates about Pendragon Kids episodes and the book
  <i>Pendragon Kids: Camelot Heroes</i>.</li>
</ul>
<p>We do not sell personal information. We do not use the list to contact
children.</p>

<h2>How to unsubscribe</h2>
<p>Every email includes an unsubscribe link. You can leave at any time.
You may also write to <a href="mailto:{EMAIL}">{EMAIL}</a> and ask us to
delete your details.</p>

<h2>Who helps us run this</h2>
<p>We use these processors:</p>
<ul>
  <li><b>MailerLite</b> — stores the mailing list, sends the confirmation
  and later emails, and hosts the signup form;</li>
  <li><b>Cloudflare</b> — hosts and delivers this website.</li>
</ul>
<p>Those companies process data under their own terms, only as needed to
provide the service.</p>

<h2>Cookies and the website</h2>
<p>The public pages do not ask children to create an account. MailerLite may
use cookies or similar tools needed to show the form and prevent abuse.
Cloudflare may process technical logs (such as IP address and browser type)
to keep the site online and secure.</p>

<h2>How long we keep it</h2>
<p>We keep a subscriber’s email while they remain on the list. After you
unsubscribe, MailerLite keeps a suppression record so we do not email you
again.</p>

<h2>Contact</h2>
<p>Email: <a href="mailto:{EMAIL}">{EMAIL}</a><br>
Postal address: Pendragon Kids, Rua Deputado Paulo Preis, 47, Apto 207,
Florianopolis, SC, 88053-580, Brazil.</p>

<div class="bloco-pt" lang="pt-BR">
<p class="leve">Data de vigência: 31 de dezembro de 2026</p>

<h2>Quem somos</h2>
<p>A Pendragon Kids é uma marca infantil bilíngue (inglês primeiro, português
em seguida), criada por Pete Michael. Este site fala com pais e responsáveis.
Ele não se dirige às crianças como usuárias.</p>

<h2>O que coletamos</h2>
<p>Se você pedir as páginas grátis para colorir, coletamos apenas:</p>
<ul>
  <li>o e-mail do pai, da mãe ou do responsável (obrigatório);</li>
  <li>o primeiro nome, se você quiser informar.</li>
</ul>
<p>O formulário é para adultos com 18 anos ou mais. Não coletamos nome, idade,
foto, escola, localização nem qualquer outro dado pessoal de crianças menores
de 13 anos. Por favor, não nos envie dados de uma criança.</p>

<h2>Como coletamos</h2>
<p>O formulário em <a href="/free/">/free/</a> é do MailerLite. Usamos
confirmação dupla: depois do cadastro, enviamos um e-mail de confirmação.
Só incluímos o endereço na lista depois que você confirma.</p>

<h2>Para que usamos</h2>
<p>Usamos o e-mail para:</p>
<ul>
  <li>enviar as páginas para imprimir e colorir;</li>
  <li>enviar, de vez em quando, novidades sobre os episódios e o livro
  <i>Pendragon Kids: Camelot Heroes</i>.</li>
</ul>
<p>Não vendemos dados pessoais. Não usamos a lista para falar com crianças.</p>

<h2>Como sair da lista</h2>
<p>Todo e-mail traz um link para cancelar a inscrição. Você pode sair quando
quiser. Também pode escrever para <a href="mailto:{EMAIL}">{EMAIL}</a> e
pedir a exclusão dos seus dados.</p>

<h2>Quem nos ajuda a operar</h2>
<p>Usamos estes prestadores:</p>
<ul>
  <li><b>MailerLite</b> — guarda a lista, envia a confirmação e os e-mails
  seguintes, e hospeda o formulário;</li>
  <li><b>Cloudflare</b> — hospeda e entrega este site.</li>
</ul>

<h2>Cookies e o site</h2>
<p>As páginas públicas não pedem conta para crianças. O MailerLite pode usar
cookies ou recursos parecidos para mostrar o formulário e evitar abuso. A
Cloudflare pode tratar registros técnicos (como endereço IP e tipo de
navegador) para manter o site no ar e seguro.</p>

<h2>Por quanto tempo guardamos</h2>
<p>Guardamos o e-mail enquanto a pessoa permanece na lista. Depois do
cancelamento, o MailerLite mantém um registro de bloqueio para não voltar
a escrever.</p>

<h2>Contato</h2>
<p>E-mail: <a href="mailto:{EMAIL}">{EMAIL}</a><br>
Endereço postal: Pendragon Kids, Rua Deputado Paulo Preis, 47, Apto 207,
Florianópolis, SC, 88053-580, Brasil.</p>
</div>
</article>
""",
        caminho_raiz="..",
        capa=("Privacy Policy",
              "English first, Portuguese below. We collect a grown-up email only.")))

    escrever("watch/index.html", pagina(
        "Stories and songs — Pendragon Kids",
        "Little Camelot stories and sing-along songs with Arthur and the "
        "Camelot Heroes, for children aged 4 to 8.",
        f"""<h2>Watch and sing along</h2>
<p>Short stories and songs with Arthur and the Camelot Heroes — made to be
watched with a grown-up, then turned into something to draw.</p>

<div class="episodio">
  <b>S01E01 &middot; Arthur Discovers Camelot</b>
  <span>The first story &mdash; with a sing-along version.</span>
</div>
<div class="episodio">
  <b>S01E02 &middot; Come Meet the Camelot Heroes</b>
  <span>All nine heroes, one by one &mdash; with a sing-along version.</span>
</div>

<p style="margin-top:22px">
  <a class="botao" href="{YOUTUBE}">Watch on YouTube</a>
</p>
<p class="leve" style="margin-top:14px">Shorter versions on
  <a href="{INSTAGRAM}">Instagram</a> and <a href="{TIKTOK}">TikTok</a>.</p>

<h2 style="margin-top:50px">Then colour what you watched</h2>
<p>Every hero in the stories has a page here. Parents and guardians can ask
for the free colouring pages by email.</p>
<a class="botao botao--calmo" href="/heroes/">Meet the nine heroes</a>

<div class="aviso">
  <b>For grown-ups.</b> Our videos are marked as made for children, which means
  no comments and no notifications &mdash; so the conversation happens in our
  <a href="{GRUPO_FB}">Facebook group</a> and by email, with adults.
</div>
""",
        caminho_raiz="..",
        capa=("Stories and songs",
              "Little adventures from Camelot, made to watch together and then draw.")))

    escrever("404.html", pagina(
        "Page not found — Pendragon Kids",
        "This page is not on the Pendragon Kids site.",
        """<h2>This page is not here</h2>
<p>The free coloring pages are sent by email to a parent or guardian.
If you were looking for a printable, start from the free pages form.</p>
<p class="pt">As páginas para colorir seguem por e-mail para um responsável.
Se você procurava um arquivo para imprimir, comece pelo formulário.</p>
<p style="margin-top:22px"><a class="botao" href="/free/">Go to the free pages</a></p>
""",
        caminho_raiz="/",
        robots="noindex, nofollow",
        capa=("Page not found",
              "The address may have moved. The free pages are on the signup page.")))

    paginas = sorted(p.relative_to(SAIDA).as_posix() for p in SAIDA.rglob("index.html"))
    escrever_sitemap(paginas)
    return paginas


if __name__ == "__main__":
    paginas = construir()
    print(f"site gerado em {SAIDA}")
    for p in paginas:
        print("  ", p)
    print("\nDownload URLs (keep these stable):")
    for nome, heroi in PDFS:
        print(f"  {heroi}: {SITE}/{DL_DIR}/{nome}")
    tamanho = sum(f.stat().st_size for f in SAIDA.rglob("*") if f.is_file())
    print(f"\n{len(list(SAIDA.rglob('*')))} arquivos · {tamanho/1024/1024:.1f} MB")
