# 📰 Bot de Monitoramento Naver News — BLACKPINK

Bot automatizado desenvolvido em **Python** para monitorar em tempo real matérias jornalísticas sul-coreanas e internacionais sobre o **BLACKPINK** (grupo e projetos solo de Jisoo, Jennie, Rosé e Lisa) no **Naver News**, traduzindo automaticamente as manchetes para o português do Brasil e enviando alertas instantâneos no **Telegram**.

---

## ✨ Funcionalidades Principais

* **Monitoramento Multi-Categoria:** Busca contínua e segmentada por termos em coreano e inglês para `BLACKPINK`, `JISOO`, `JENNIE`, `ROSÉ` e `LISA` diretamente na aba de notícias oficiais do Naver (`where=news&sort=1`).
* **Filtragem de Ruído e Relevância:**
  * Ignora blogs, cafés e conteúdos não jornalísticos.
  * Valida a presença obrigatória dos termos-chave no título da matéria.
  * **Blacklist configurável:** bloqueia automaticamente conteúdos repetitivos ou irrelevantes para cobertura editorial (como rankings de reputação de marca e horóscopos).
* **Controle Anti-Duplicatas com SQLite:** Armazena os links limpos das matérias já processadas em um banco de dados local (`noticias.db`), evitando alertas repetidos e realizando uma catalogação silenciosa na primeira execução.
* **Tradução Resiliente em 3 Camadas (IA + Fallback):**
  1. **Camada 1 (Principal):** Tradução contextualizada para português jornalístico via **Google Gemini API (`gemini-3.8-flash`)**, preservando nomes artísticos e termos da indústria do K-pop.
  2. **Camada 2 (Reserva IA):** Fallback automático com retentativa para **`gemini-3.8-flash-lite`** em caso de picos de tráfego (`503 UNAVAILABLE`).
  3. **Camada 3 (Plano C):** Fallback imediato via **`deep-translator` (Google Tradutor)**, garantindo que nenhuma manchete chegue sem tradução.
* **Pronto para Nuvem 24/7:** Inclui um servidor HTTP leve (`http.server` + `threading`) rodando em segundo plano para atender verificações de saúde (*health checks*) em plataformas como **Render** e **Koyeb**.

---

## 🛠️ Tecnologias Utilizadas

* **Linguagem:** Python 3
* **Web Scraping:** `requests` & `BeautifulSoup4`
* **Inteligência Artificial & Tradução:** `google-genai` (Gemini API) & `deep-translator`
* **Mensageria:** Telegram Bot API
* **Banco de Dados:** SQLite3
* **Configuração & Deploy:** `python-dotenv`, Render & UptimeRobot

---

## 📂 Estrutura do Projeto

```text
bot-noticias-naver/
├── main.py              # Código principal (scraper, filtros, tradutor, banco e servidor HTTP)
├── requirements.txt     # Dependências do projeto
├── .gitignore           # Proteção de arquivos sensíveis (.env, venv/, noticias.db)
└── README.md            # Documentação do projeto