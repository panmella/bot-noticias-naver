import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
import html
import os
import sqlite3
import time
from urllib.parse import quote
import requests
from bs4 import BeautifulSoup
from deep_translator import GoogleTranslator
from dotenv import load_dotenv
from google import genai

load_dotenv()

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

client_gemini = genai.Client(api_key=GEMINI_API_KEY) if GEMINI_API_KEY else None

# Termos de busca no Naver News (Coreano e Inglês)
TERMOS_BUSCA = {
    "BLACKPINK": ["블랙핑크", "BLACKPINK"],
    "JISOO": ["블랙핑크 지수", "지수 블랙핑크", "JISOO BLACKPINK"],
    "JENNIE": ["블랙핑크 제니", "제니 블랙핑크", "JENNIE BLACKPINK"],
    "ROSÉ": ["블랙핑크 로제", "로제 블랙핑크", "ROSÉ BLACKPINK"],
    "LISA": ["블랙핑크 리사", "리사 블랙핑크", "LISA BLACKPINK"],
}

# Palavras obrigatórias no título para garantir relevância real
PALAVRAS_TITULO = [
    "블랙핑크", "blackpink",
    "지수", "jisoo",
    "제니", "jennie",
    "로제", "rosé", "rose",
    "리사", "lisa"
]

# Blacklist: palavras no título que indicam spam/matérias repetitivas para ignorar
PALAVRAS_BLOQUEADAS = [
    "브랜드평판",   # Ranking de reputação de marca
    "오늘의 운세",   # Horóscopo do dia
    "별자리 운세",   # Horóscopo dos signos
    "띠별 운세",     # Horóscopo chinês
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Accept-Language": "ko-KR,ko;q=0.9,en-US;q=0.8,en;q=0.7",
}


def iniciar_banco():
    conn = sqlite3.connect("noticias.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS noticias_enviadas (
            link TEXT PRIMARY KEY,
            titulo TEXT,
            categoria TEXT,
            data_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    return conn


def noticia_ja_existe(conn, link):
    cursor = conn.cursor()
    cursor.execute("SELECT 1 FROM noticias_enviadas WHERE link = ?", (link,))
    return cursor.fetchone() is not None


def salvar_noticia(conn, link, titulo, categoria):
    cursor = conn.cursor()
    cursor.execute(
        "INSERT OR IGNORE INTO noticias_enviadas (link, titulo, categoria) VALUES (?, ?, ?)",
        (link, titulo, categoria)
    )
    conn.commit()


def limpar_link_naver(url):
    if "n.news.naver.com" in url:
        return url.split("?")[0]
    return url


def titulo_relevante(titulo):
    titulo_lower = titulo.lower()
    if any(bloqueada in titulo_lower for bloqueada in PALAVRAS_BLOQUEADAS):
        return False
    return any(palavra in titulo_lower for palavra in PALAVRAS_TITULO)


def traduzir_titulo(titulo_original):
    prompt = (
        "Traduza a manchete de notícia coreana/inglesa abaixo sobre K-pop para o português do Brasil, "
        "com tom jornalístico natural e direto. Mantenha os nomes artísticos (BLACKPINK, Jisoo, Jennie, Rosé, Lisa) "
        "e nomes de agências/programas exatamente como são conhecidos. "
        "Responda APENAS com a tradução da manchete, sem aspas, sem explicações e sem texto extra.\n\n"
        f"Manchete: {titulo_original}"
    )

    # Camada 1 e 2: Gemini (principal e reserva)
    if client_gemini:
        modelos_para_tentar = ["gemini-3.8-flash", "gemini-3.5-flash-lite"]
        for modelo in modelos_para_tentar:
            for tentativa in range(2):
                try:
                    resposta = client_gemini.models.generate_content(
                        model=modelo,
                        contents=prompt,
                    )
                    return resposta.text.strip()
                except Exception as e:
                    print(f"[AVISO] Tentativa {tentativa + 1} no {modelo} falhou: {e}")
                    time.sleep(2)

    # Camada 3: Plano C com Google Tradutor tradicional
    try:
        return GoogleTranslator(source="auto", target="pt").translate(titulo_original)
    except Exception as e:
        print(f"[AVISO] Plano C (Google Translator) falhou: {e}")
        return None


def buscar_naver_news(query):
    url = f"https://search.naver.com/search.naver?where=news&query={quote(query)}&sort=1"
    resposta = requests.get(url, headers=HEADERS, timeout=15)
    resposta.raise_for_status()

    soup = BeautifulSoup(resposta.text, "html.parser")
    resultados = []
    links_vistos_na_pagina = set()

    for a in soup.find_all("a", href=True):
        href = a["href"]
        titulo = a.get_text(" ", strip=True)

        eh_link_noticia = (
            "n.news.naver.com/mnews/article/" in href
            or "entertain.naver.com/read" in href
            or (href.startswith("http") and "naver.com" not in href and len(titulo) >= 18)
        )

        if not eh_link_noticia:
            continue

        if titulo in ["네이버뉴스", "언론사 선정", "관련뉴스 전체보기"] or len(titulo) < 12:
            continue

        link_limpo = limpar_link_naver(href)
        if link_limpo in links_vistos_na_pagina:
            continue

        links_vistos_na_pagina.add(link_limpo)
        resultados.append((titulo, link_limpo))

    return resultados


def enviar_telegram(categoria, titulo, link):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    traducao = traduzir_titulo(titulo)

    titulo_seguro = html.escape(titulo)

    if traducao:
        traducao_segura = html.escape(traducao)
        mensagem = (
            f"🚨 <b>[NAVER NEWS | {categoria}]</b>\n\n"
            f"🇧🇷 <b>{traducao_segura}</b>\n"
            f"🇰🇷 <i>{titulo_seguro}</i>\n\n"
            f"🔗 <a href='{link}'>Ler matéria original</a>"
        )
    else:
        mensagem = (
            f"🚨 <b>[NAVER NEWS | {categoria}]</b>\n\n"
            f"📰 {titulo_seguro}\n\n"
            f"🔗 <a href='{link}'>Ler matéria original</a>"
        )

    payload = {
        "chat_id": CHAT_ID,
        "text": mensagem,
        "parse_mode": "HTML",
        "disable_web_page_preview": False,
    }
    resp = requests.post(url, json=payload, timeout=15)
    resp.raise_for_status()


def executar_varredura(conn, modo_silencioso=False):
    novas_encontradas = 0

    for categoria, queries in TERMOS_BUSCA.items():
        print(f"🔎 Buscando: {categoria}...")
        for query in queries:
            try:
                noticias = buscar_naver_news(query)
                for titulo, link in noticias:
                    if not titulo_relevante(titulo):
                        continue

                    if noticia_ja_existe(conn, link):
                        continue

                    salvar_noticia(conn, link, titulo, categoria)
                    novas_encontradas += 1

                    if not modo_silencioso:
                        enviar_telegram(categoria, titulo, link)
                        print(f"[ENVIADA] ({categoria}) {titulo}")
                        time.sleep(1)

                time.sleep(1.5)
            except Exception as e:
                print(f"[ERRO] Falha ao buscar '{query}': {e}")

    return novas_encontradas

class HealthCheckHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Bot Naver News online!")

    def log_message(self, format, *args):
        pass  # Silencia logs de ping para não sujar o terminal


def iniciar_servidor_web():
    porta = int(os.environ.get("PORT", 8000))
    servidor = HTTPServer(("0.0.0.0", porta), HealthCheckHandler)
    servidor.serve_forever()


def main():
    threading.Thread(target=iniciar_servidor_web, daemon=True).start()
    if not BOT_TOKEN or not CHAT_ID:
        print("ERRO: Preencha TELEGRAM_BOT_TOKEN e TELEGRAM_CHAT_ID no arquivo .env")
        return

    conn = iniciar_banco()

    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM noticias_enviadas")
    total_salvo = cursor.fetchone()[0]

    if total_salvo == 0:
        print("Primeira execução: catalogando notícias atuais para não inundar seu Telegram...")
        qtd = executar_varredura(conn, modo_silencioso=True)
        print(f"Pronto! {qtd} notícias antigas registradas no banco. Monitorando novidades a partir de agora!")
        requests.post(
            f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
            json={
                "chat_id": CHAT_ID,
                "text": "✅ <b>Monitoramento Naver News ativado!</b>\nAvisarei assim que saírem novas matérias sobre BLACKPINK, Jisoo, Jennie, Rosé e Lisa.",
                "parse_mode": "HTML",
            },
        )

    while True:
        print("\nVerificando novas notícias no Naver...")
        novas = executar_varredura(conn, modo_silencioso=False)
        if novas == 0:
            print("Nenhuma notícia nova no momento. Aguardando 2 minutos...")
        time.sleep(120)


if __name__ == "__main__":
    main()