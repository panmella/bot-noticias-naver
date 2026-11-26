# 📰 Bot de Monitoramento Naver News — BLACKPINK

Bot automatizado desenvolvido em **Python** para monitorar continuamente (em ciclos de **2 minutos**) matérias jornalísticas sul-coreanas e internacionais sobre o **BLACKPINK** (grupo e projetos solo de Jisoo, Jennie, Rosé e Lisa) no **Naver News**, traduzindo as manchetes para o português do Brasil e enviando alertas no **Telegram**.

---

## ✨ Funcionalidades Principais

* **Monitoramento Multi-Categoria:** Busca contínua e segmentada por termos em coreano e inglês para `BLACKPINK`, `JISOO`, `JENNIE`, `ROSÉ` e `LISA` na aba de notícias do Naver (`where=news&sort=1`), com pausas entre requisições.
* **Filtragem de Ruído e Relevância:**
  * Ignora blogs, cafés e conteúdos não jornalísticos.
  * Valida a presença obrigatória dos termos-chave no título da matéria.
  * **Blacklist configurável:** bloqueia automaticamente conteúdos repetitivos (como rankings de reputação de marca e horóscopos).
* **Controle Anti-Duplicatas com SQLite:** Armazena apenas os links limpos e manchetes das matérias já processadas em um banco de dados local (`noticias.db`), evitando alertas repetidos e realizando catalogação silenciosa na primeira execução.
* **Tradução Resiliente em 3 Camadas (IA + Fallback):**
  1. **Camada 1 (Principal):** Tradução contextualizada para português jornalístico via **Google Gemini API (`gemini-3.8-flash`)**, preservando nomes artísticos e termos do universo K-pop.
  2. **Camada 2 (Reserva IA):** Fallback automático com retentativa para **`gemini-3.5-flash-lite`** em caso de instabilidade ou pico de tráfego (`503 UNAVAILABLE`).
  3. **Camada 3 (Plano C):** Fallback imediato via **`deep-translator` (Google Tradutor)**, garantindo que nenhuma manchete chegue sem tradução.
* **Pronto para Nuvem 24/7:** Inclui um servidor HTTP leve (`http.server` + `threading`) rodando em segundo plano para atender verificações de saúde (*health checks*) em plataformas PaaS.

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

* `main.py` — Código principal (scraper, filtros, tradutor em 3 camadas, SQLite e servidor HTTP)
* `requirements.txt` — Dependências do projeto
* `.env.example` — Modelo de variáveis de ambiente necessárias
* `.gitignore` — Proteção de arquivos sensíveis (`.env`, `venv/`, `noticias.db`)
* `README.md` — Documentação do projeto

---

## 🚀 Como Executar Localmente

1. **Clone o repositório e entre na pasta:**
   `git clone https://github.com/panmella/bot-noticias-naver.git && cd bot-noticias-naver`
2. **Crie e ative um ambiente virtual:**
   * Windows: `python -m venv venv` e depois `.\venv\Scripts\activate`
   * Linux/macOS: `python3 -m venv venv` e depois `source venv/bin/activate`
3. **Instale as dependências:**
   `pip install -r requirements.txt`
4. **Configure as variáveis de ambiente:**
   Copie o arquivo `.env.example` para `.env` e preencha com suas credenciais (`TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID` e `GEMINI_API_KEY`).
5. **Execute o bot:**
   `python main.py`

---

## ☁️ Deploy 24/7 na Nuvem

* **Build Command:** `pip install -r requirements.txt`
* **Start Command:** `python main.py`
* **Variáveis de Ambiente:** `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID` e `GEMINI_API_KEY` configuradas no painel da **Render**.
* **Keep-Alive:** Monitorado via ping HTTP a cada 5 minutos com **UptimeRobot** para evitar hibernação no plano gratuito.

---

## ⚠️ Cuidados e Limitações

* **Frequência controlada:** O bot consulta o portal a cada **2 minutos**, com pausas entre cada requisição para evitar sobrecarga.
* **Direitos autorais:** Armazena apenas **título e link** no banco SQLite para controle de duplicatas, sem republicar o conteúdo integral das matérias.
* **Dependência de estrutura HTML:** Por realizar web scraping na página pública de busca do Naver News, alterações futuras no layout do site podem exigir ajustes nos seletores.
* **Revisão editorial:** As traduções geradas por IA funcionam como triagem rápida e passam por revisão humana e checagem de contexto antes de qualquer publicação.

---

Desenvolvido por **Panmella** @panmella https://github.com/panmella.