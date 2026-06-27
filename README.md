# AI-Driven LinkedIn Post Engine

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11+-3776AB.svg?logo=python&logoColor=white)](https://python.org)
[![Node.js 18+](https://img.shields.io/badge/Node.js-18+-339933.svg?logo=node.js&logoColor=white)](https://nodejs.org)

A **fully-automated content generation pipeline** that fetches AI-related news, creates premium-look LinkedIn posts (carousel PDFs, infographics, daily-paper HTML/PDF), and publishes them to Slack (or directly to LinkedIn) on a configurable schedule. The visual style is intentionally high-tech: dark-mode, neon-glow, dot-grid backgrounds, and AI-themed illustrations generated on-the-fly.

---

## 📸 Example Outputs

<table>
  <tr>
    <td align="center" width="50%">
      <img src="docs/examples/infographic-example.png" alt="Infographic Example" width="400"/>
      <br/>
      <b>📊 Auto-generated Infographic</b>
      <br/>
      <sub>Clean bar-chart infographic with data visualization, generated and rendered automatically each run.</sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/examples/carousel-example.png" alt="Carousel Slide Example" width="400"/>
      <br/>
      <b>🎨 AI Stack Carousel Slide</b>
      <br/>
      <sub>Dark-mode carousel slide with neon-glow styling, compiled into a multi-page PDF for LinkedIn.</sub>
    </td>
  </tr>
</table>

📄 **[View Sample Daily Paper PDF →](docs/examples/daily-paper-example.pdf)**  
*A full newspaper-style HTML/PDF with all 11 posts, carousel previews, and infographic — generated in a single run.*

---

## 📋 Table of Contents

- [Example Outputs](#-example-outputs)
- [Features](#-features)
- [Architecture Overview](#️-architecture-overview)
- [Prerequisites](#-prerequisites)
- [Installation](#-installation)
- [Configuration (`.env`)](#️-configuration-env)
- [Running the Pipeline](#️-running-the-pipeline)
- [Scheduling](#-scheduling-daily-automation)
- [LinkedIn Publishing (Optional)](#-linkedin-publishing-optional)
- [Contributing](#-contributing)
- [License](#-license)
- [Credits](#-credits)

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| 🤖 **AI-driven copy** | Uses OpenRouter (Claude 3.5, GPT-4o, Gemini 2.5 Flash) or Anthropic to turn raw news into concise LinkedIn-style captions |
| 🎨 **Auto image generation** | Creates dark-mode, neon-glow graphics for each carousel slide and infographic |
| 📑 **Carousel & infographic rendering** | Node.js scripts apply dot-grid backgrounds, neon glows and compile PNGs into a single PDF carousel |
| 📰 **Daily-paper output** | Merges carousel, infographic and textual copy into an HTML newsletter and PDF |
| 💬 **Slack delivery** | Ships the final assets to a Slack channel for quick QA |
| 🔗 **Optional LinkedIn API posting** | Upload media and publish the post automatically with OAuth2 |
| ⏰ **Fully schedule-able** | Run the whole flow daily via Windows Task Scheduler or cron-style scripts |
| 🔌 **Extensible** | Add new data sources, LLM providers, or visual themes with minimal code changes |

---

## 🏗️ Architecture Overview

```
AI-Driven-LinkedIn-Post-Engine/
│
├── 📄 .env.example                # Template for secrets & API keys
├── 📄 requirements.txt            # Python dependencies
├── 📄 LICENSE                     # MIT License
│
├── 📂 carousel-routine/           # Node.js helpers for building carousels
│   ├── package.json
│   ├── render.js                  # Puppeteer-based slide renderer
│   ├── render-pdf.js              # PDF compilation from slide PNGs
│   ├── compile_pdf.js             # Multi-image → single PDF
│   ├── capture_source.js          # HTML → PNG screenshot
│   ├── screenshot_all.js          # Batch screenshot utility
│   └── cap_infographic*.js        # Infographic capture scripts
│
├── 📂 commands/                   # Skill / prompt documents
│   └── linkedin-content.md        # Master content generation prompt
│
├── 📂 skills/                     # LLM skill definitions & formats
│   ├── branded-carousel/          # Carousel HTML templates & SKILL.md
│   ├── illustration-formats/      # Visual format specifications
│   ├── linkedin-ai-news-engine/   # AI news post generation rules
│   └── linkedin-performance-engine/ # Performance post generation rules
│
├── 📂 docs/examples/              # Sample outputs for README
│
├── 🐍 Core Pipeline Scripts
│   ├── generate_all_content_gemini.py   # ⭐ Master orchestrator
│   ├── fetch_ai_news_rss.py             # Pull AI news via RSS
│   ├── fetch_reddit_*.py                # Reddit AI posts (Apify/RSS/fallback)
│   ├── generate_posts_via_openrouter.py # LLM prompting via OpenRouter
│   ├── generate_posts_via_anthropic.py  # LLM prompting via Anthropic
│   ├── generate_carousel_today.py       # Build carousel slide HTML
│   ├── generate_infographic_today.py    # Build infographic JSON → PNG
│   ├── generate_daily_paper.py          # Merge into newspaper HTML/PDF
│   └── send_to_slack.py                 # Deliver assets to Slack
│
└── 🤖 Automation Scripts
    ├── schedule_all_posts.cjs           # Full LinkedIn scheduling
    ├── schedule_four_posts.cjs          # Selective post scheduling
    ├── edit_scheduled_posts.cjs         # Modify scheduled content
    └── verify_scheduled_posts.cjs       # Verify post scheduling
```

---

## 📦 Prerequisites

| Tool | Minimum Version |
|------|-----------------|
| **Python** | 3.11+ |
| **Node.js** | 18+ |
| **Git** | any |
| **PowerShell** (Windows) | — |
| **Slack bot token** (optional) | — |
| **LinkedIn app** (optional) — client ID/secret, OAuth redirect URL | — |

---

## 🔧 Installation

```bash
# 1️⃣ Clone the repository
git clone https://github.com/amansharma2005/AI-Driven-LinkedIn-Post-Engine.git
cd AI-Driven-LinkedIn-Post-Engine

# 2️⃣ Set up a Python virtual environment
python -m venv venv
# Windows PowerShell:
.\venv\Scripts\Activate.ps1
# macOS / Linux:
# source venv/bin/activate
pip install -r requirements.txt

# 3️⃣ Install Node dependencies for the carousel routine
cd carousel-routine
npm install
cd ..

# 4️⃣ Copy the environment template and fill in your keys
cp .env.example .env
# Edit .env with your API keys
```

---

## ⚙️ Configuration (`.env`)

Copy `.env.example` to `.env` and fill in your values. At minimum you need:

```text
# LLM providers (at least one)
OPENROUTER_API_KEY=your_openrouter_key
GEMINI_API_KEY=your_gemini_key

# Data fetching
APIFY_API_KEY=your_apify_key

# Slack (optional — used for delivery & QA)
SLACK_BOT_TOKEN=xoxb-your-slack-bot-token
```

> **Note:** See `.env.example` for the full list of supported environment variables.

---

## ▶️ Running the Pipeline

The simplest way is to execute the master orchestrator:

```bash
python generate_all_content_gemini.py
```

Or run the core steps manually:

```bash
# 1. Fetch content
python fetch_ai_news_rss.py
python fetch_reddit_rss.py       # or fetch_reddit_apify.py

# 2. Generate posts
python generate_posts_via_openrouter.py   # or generate_posts_via_anthropic.py

# 3. Build visual assets
python generate_carousel_today.py
node carousel-routine/render.js
python generate_infographic_today.py

# 4. Generate daily paper
python generate_daily_paper.py

# 5. Deliver to Slack
python send_to_slack.py
```

All generated assets are placed in the project directory with date-stamped filenames.

---

## ⏰ Scheduling (Daily Automation)

### Windows Task Scheduler (recommended)
1. Create a batch file `run_pipeline.bat`:
```bat
@echo off
cd /d "%~dp0"
call venv\Scripts\activate
python generate_all_content_gemini.py
```
2. Open **Task Scheduler** → **Create Basic Task** →
   - **Trigger:** Daily at 08:00 (or your preferred time)
   - **Action:** Start a program → path to `run_pipeline.bat`
3. Save. The pipeline will now run automatically each day.

### Cron-style (Node) alternative
```bash
node schedule_all_posts.cjs
```
Edit the script's schedule configuration if you need a different cadence.

---

## 🔗 LinkedIn Publishing (Optional)

1. Create a LinkedIn Developer App at [linkedin.com/developers](https://www.linkedin.com/developers/).
2. Add redirect URL `http://localhost:8080/callback` to your app settings.
3. Open the OAuth authorization URL in a browser:
```
https://www.linkedin.com/oauth/v2/authorization?response_type=code&client_id=YOUR_CLIENT_ID&redirect_uri=http%3A%2F%2Flocalhost%3A8080%2Fcallback&scope=r_liteprofile%20r_emailaddress%20w_member_social
```
4. Authorize the app, copy the `code=` query parameter from the redirected URL.
5. Exchange the code for an access token and save it to `linkedin_token.txt`.
6. The scheduling scripts will use this token to upload media and publish posts.

---

## 🤝 Contributing

1. Fork the repository.
2. Create a new branch (`git checkout -b feature/awesome-feature`).
3. Make your changes — run `black .` and `prettier --write .` to keep formatting consistent.
4. Submit a Pull Request with a clear description of the changes.

All contributions are welcomed — whether it's a new data source, a visual theme, or a bug-fix.

---

## 📄 License

MIT License — see the [LICENSE](LICENSE) file for details.

---

## 🙏 Credits

**Aman Sharma** — primary author and maintainer.

- GitHub: [@amansharma2005](https://github.com/amansharma2005)

---

*Happy automating! 🚀*
