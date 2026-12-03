[Español](README.md) · **English**

# Job Seeker Skills for Claude Code

Two [Claude Code](https://claude.com/claude-code) skills for a methodical job search. One brings your **CV and LinkedIn profile** up to date with verified facts. The other runs your **email applications** end to end: it evaluates the job posting, writes the email, then handles follow-ups, interview prep and metrics.

They adapt to you: the agent interviews you, learns what you are looking for and what must not be said, and keeps everything in your own folder. Nothing leaves your computer without your OK.

## Language: please read this first

This project is **Spanish-first**. Here is what that means for you:

| Part | Language |
|---|---|
| Your conversation with Claude | **Yours.** The skills tell Claude to talk to you in your language, so you can work entirely in English |
| Emails to companies, your CV and LinkedIn texts | **Whatever you choose.** Email templates exist in English, Spanish and Portuguese, and you can add more languages |
| Script commands, Excel columns, application stages, dashboard, folder names | **Spanish.** Claude runs the commands for you, but the tracking spreadsheet and dashboard you look at are in Spanish (see the [glossary](#glossary)) |
| Detailed guides in `docs/` and the skill instructions | Spanish. The key points are summarized in this README |

If you are comfortable with a Spanish spreadsheet and dashboard, everything works.

## What's included

| Skill | What it does |
|---|---|
| **`cv-linkedin`** | Reads your current CV and LinkedIn profile, gives you a diagnosis, interviews you to rebuild achievements with real numbers and keeps a base of verified facts. It writes your CV as text and generates the PDFs: a version for people and a version for applicant tracking systems (ATS), in several languages, 1 or 2 pages, A4, Letter or Legal, with or without a photo. It checks how an ATS reads the PDF, audits your LinkedIn profile and prepares every change ready to paste or to apply with Claude in Chrome. |
| **`postulaciones`** (applications) | Reads job postings (screenshots, links, or searches on LinkedIn and job boards) and lists of company emails. It scores each posting from 1 to 5 with an evidence table against your CV, works out the net salary and runs a legitimacy check against scams. It writes personalized emails with your CV attached and leaves them in your Gmail Drafts or sends them, always with your OK. Everything goes into an Excel tracker: it blocks duplicates, detects replies and bounces, suggests follow-ups, prepares each interview from a bank of STAR stories and builds a dashboard. |

You can use either skill on its own or both together: `postulaciones` uses the facts verified by `cv-linkedin` as its source of truth.

**LinkedIn without copying and pasting field by field.** Both skills prepare instructions for **Claude in Chrome**, Claude's browser extension. With your LinkedIn session open and your OK at every step, it applies all the approved changes to your profile, including profiles in other languages. It can also fill in the "Easy Apply" forms of the postings you picked. At the end it hands you a log; Claude Code checks it and prepares the next session.

```mermaid
flowchart LR
    F["datos/fuentes<br/>current CV, LinkedIn,<br/>certificates"] --> CV["/cv-linkedin"]
    CV --> P["datos/perfil<br/>verified facts,<br/>CV PDFs, LinkedIn<br/>changes"]
    P --> PO["/postulaciones"]
    O["Job postings and<br/>company email lists"] --> PO
    PO --> G["Gmail<br/>drafts or sends"]
    PO --> X["Excel, interviews<br/>and dashboard"]
```

## Requirements

- [Claude Code](https://claude.com/claude-code) (terminal, desktop app or VS Code extension).
- Python 3.10 or later, with `pip install openpyxl pypdf`. Optional: `pip install pymupdf` to review the CV page by page as images.
- Google Chrome, Microsoft Edge or Chromium, to generate the CV PDFs.
- To create drafts or send from the script: a Gmail account with 2-Step Verification (see [Gmail setup](#gmail-setup)). Without it, the agent still prepares the emails and you send them yourself.
- Optional: the **Claude in Chrome** extension, to apply LinkedIn changes or fill in application forms under your supervision.

## Installation

### Option A: clone the repository (recommended)

Your job search lives inside the repository folder, in `datos/` ("data"), which git ignores.

```bash
git clone https://github.com/Saibot01/job-seeker-skills.git my-job-search
cd my-job-search
pip install openpyxl pypdf
claude
```

Inside Claude Code, the skills show up as `/cv-linkedin` and `/postulaciones`.

### Option B: install as a plugin

The skills become available in any folder. Inside Claude Code:

```text
/plugin marketplace add Saibot01/job-seeker-skills
/plugin install job-seeker@job-seeker-skills
```

Then open Claude Code in the folder where you want to keep your job search. The skills are called `/job-seeker:cv-linkedin` and `/job-seeker:postulaciones`, and they create a `datos/` folder there. If that folder is a git repository, add `datos/` to its `.gitignore`.

## Getting started

1. **Put your files in `datos/fuentes/`** ("sources"): your current CV (PDF or Word), the PDF of your LinkedIn profile (on your profile: **More → Save to PDF**), certificates and, if you like, 3 to 5 job postings you are interested in.
   - Add a **full-page screenshot** of your profile: LinkedIn's export leaves out part of what visitors see (Featured, "Open to work", stats, the full skills list). Any extension or tool that captures the whole page works. As a suggestion, [GoFullPage](https://chromewebstore.google.com/search/GoFullPage) does it in one click; without installing anything, use Ctrl+Shift+S → "Capture full page" in Edge. First expand every "see more", and capture the "Show all skills" page separately.
2. **Type `/cv-linkedin`** and say you want to work in English. The agent reads everything, shows you a diagnosis and asks questions in short rounds. You approve each step before moving on: the facts, the CV content, the design, the PDF for people, the ATS PDF and the LinkedIn changes. You can stop at any time; next time it resumes from `datos/perfil/datos-y-decisiones.md`.
3. **Type `/postulaciones`.** The first time, it walks you through setup: sender name and signature, which CV to attach in each language, your salary expectation, what you are looking for, what must never be said, and your introduction texts. You approve each part.
4. **Set up Gmail** if you want emails to land in your Drafts with the CV attached ([how](#gmail-setup)). Before the first real send, the agent sends a test to your own inbox.
5. **Load whatever you have to apply to:** job posting screenshots, links, or a list of company emails ([where and how](#loading-job-postings-and-company-lists)). If you have nothing yet, ask it to search for postings.

### Day to day

Open Claude Code in your folder and type `/postulaciones`. The agent checks Gmail and tells you what's new: replies, interviews to prepare, overdue follow-ups, unsent drafts and how many sends you have left today. Then you can ask things like:

- "I left 3 job posting screenshots, evaluate them."
- "Search for postings from the last week."
- "I left a list of software companies' HR emails, let's put together a batch."
- "Acme replied, which stage should I set?"
- "I have a technical interview with P-0012 on Thursday, help me prepare."
- "How much is 3,500 gross in net terms?"

To see the metrics without opening Claude Code, double-click `actualizar-dashboard.bat` (Windows) or run `sh actualizar-dashboard.sh` (macOS and Linux).

## Loading job postings and company lists

There are four ways to give the applications agent work. No commands needed: drop the file in its folder, or paste the text in the chat, and ask. The folders are created during the first `/postulaciones` setup.

| What you have | Where it goes | What to ask |
|---|---|---|
| **Screenshots or PDFs of job postings** (from LinkedIn, Instagram, WhatsApp, a job board...) | `datos/postulaciones/entrada/ofertas/`, as png, jpg or pdf. One screenshot can hold several postings | "Evaluate the new postings" |
| **Links or text of job postings** | Paste them in the chat | "Evaluate this posting: ..." |
| **A list of company emails,** for unsolicited applications | `datos/postulaciones/entrada/empresas/`, as Excel, CSV, text or a screenshot. You can also paste it in the chat | "Let's put together a batch from the company list" |
| **Nothing yet** | Nothing to load | "Search for postings from the last week": it checks LinkedIn Jobs and job boards using your search profile |

**For the company list** any format works. Ideally one row per company with the name, the email and, if you have them, the website, industry and country, but one address per line is enough.

**What happens to postings.** The agent evaluates each one (score, evidence table against your CV, salary and legitimacy) and recommends whether to apply. The ones you approve go into the Excel tracker with an ID (`P-0001`, `P-0002`...). Screenshots move to `entrada/ofertas/procesadas/` with the ID in front of the name, so they are never processed twice. If a posting asks you to apply through a job board or a form, it gives you the link and the ATS version of your CV.

**What happens to the list.** The agent builds a table and separates good addresses (HR, talent, jobs, careers) from doubtful ones (info@, sales@, personal addresses), and asks you what to do with those. Then it drops companies you already contacted or blocked, prioritizes by the industries in your search profile and proposes a batch that stays within your daily limit. The file stays in the folder: you can keep using it on later days, and the agent skips the addresses it already registered.

At the start of each session, the agent tells you about new screenshots and lists in those folders.

## LinkedIn with Claude in Chrome

Once you approve your profile changes in `/cv-linkedin`, the agent prepares one or more documents, one per session. Each change says which field it goes in, what text the field should have now, and the exact final text with its character count.

1. Open Chrome with your LinkedIn session and the extension's side panel.
2. Paste the session document.
3. Approve each save. The extension shows you every change before making it, and stops at any mismatch, CAPTCHA or LinkedIn warning.
4. Paste the log it gives you at the end into Claude Code. The agent checks the saved character counts, records any issues and prepares the next session.

Tips learned in practice:

- **Keep sessions to about 10 changes.** The extension has usage limits, and a long session can stop halfway through a change. If it does, the agent prepares a session that resumes from the first unfinished change and tells you what to check so nothing gets duplicated.
- **Do each profile in another language in its own session.** LinkedIn does not translate: each approved text goes in already translated. After saving other sections, the headline of a secondary-language profile can revert to the primary language, so the document asks the extension to check it at the end.
- **Changes are not copied between language profiles.** A later change, such as receiving your degree, has to be applied to every language profile.
- **Some things are better done by hand:** profile photo, banner, sometimes the location, recommendation requests and posts.

The same approach works for applying to jobs: `/postulaciones` builds a text with the postings you picked and your approved answers. The extension fills in each form and asks for your OK before submitting. Without the extension, the same documents work for doing it by hand.

LinkedIn's terms restrict bots and automated tools. A supervised edit of your own profile, at a human pace, lowers the risk but does not remove it. The full guide (in Spanish) is in [docs/linkedin-con-claude-en-chrome.md](docs/linkedin-con-claude-en-chrome.md).

## Gmail setup

The script signs in to Gmail with an **app password**: a 16-letter key that only works for this and can be revoked at any time, without changing your password.

1. Turn on 2-Step Verification for your Google account if you haven't: <https://myaccount.google.com/signinoptions/twosv>.
2. Create the app password at <https://myaccount.google.com/apppasswords>. Name it "Postulaciones" and copy the 16 letters.
3. In `datos/postulaciones/config/`, copy `.env.ejemplo` to `.env` and fill in `GMAIL_USUARIO` (your Gmail address) and `GMAIL_APP_PASSWORD` (the key).
4. Test the connection, which sends nothing:

   ```bash
   python .claude/skills/postulaciones/scripts/postulaciones.py probar-conexion
   ```

Do not paste the key into the chat: the agent is not allowed to read `.env`. If you think it leaked, revoke it on the page from step 2 and create a new one.

If Google says the option is not available, the account usually uses passkeys only, has Advanced Protection, or belongs to an organization. In that case the agent still prepares the emails and you send them with the CV attached.

## Safeguards

- **Nothing goes out without your OK.** The script does not send without `--confirmo`, and the agent only uses it after you approve the batch by its IDs.
- **Draft mode by default.** Emails land in your Gmail Drafts with the CV attached and you send them yourself. To send directly, set `modo_envio` to `envio`.
- **No duplicates.** You cannot write twice to the same address, or to another address at the same domain within 60 days, unless you approve it. The *No contactar* (do not contact) sheet blocks permanently.
- **Daily limit** on sends, with a random 25 to 60 second pause between direct sends so Gmail does not flag them as spam.
- **Confidentiality.** If you signed an NDA or there are topics you do not want mentioned, add them to `terminos_prohibidos` and the script blocks any email or attached CV that contains them.
- **No leftover placeholders.** Sending is blocked if a `{Company}` or `[Name]` is left in the text, or if the configuration still has the example values.
- **Right CV.** It checks that the PDF exists, is under 10 MB and does not come from an old-versions folder (`_anteriores`, `_backup`).
- **Scam checks.** Each posting goes through five legitimacy checks. If one asks for money, ID documents or bank details before an interview, the agent warns you and does not apply.
- **No made-up facts.** Every fact in an email, form or interview guide comes from the CV you approved.
- **Backups.** The Excel file is copied to `seguimiento/respaldos/` before every change (the last 40 are kept).

## Privacy

- Everything personal lives in `datos/`, which **git ignores**. You can `git pull` to update the skills, or publish your own fork, without uploading your CV, emails or tracker.
- Your Gmail credentials stay in `datos/postulaciones/config/.env`, on your computer only.
- When the agent searches the web, it searches by company or job title, never with your name, email or phone number.
- The agent reads LinkedIn's public job search pages and never applies or edits your profile on its own.

## Your folder

```text
datos/                            all your personal data (ignored by git)
├── fuentes/                      what you provide: current CV, LinkedIn PDF, certificates, photo
├── perfil/                       written by cv-linkedin
│   ├── datos-y-decisiones.md     verified facts, decisions and open items
│   ├── cv/
│   │   ├── fuente/               CV as text (.md) and the HTML of each version
│   │   ├── pdf/                  every PDF version
│   │   ├── correo/               the version attached to emails
│   │   ├── portales/             the ATS version for job boards and forms
│   │   └── personal/             for printing or handing over in person
│   └── linkedin/                 proposed changes and documents for Claude in Chrome
└── postulaciones/                written by postulaciones
    ├── config/                   config.json and .env (your credentials)
    ├── perfil-busqueda.md        your search profile: targets, criteria, alerts, confidentiality
    ├── entrada/                  inputs: ofertas/ (postings), empresas/ (company lists), busquedas/, lotes/
    ├── plantillas/               introduction, email, evaluation and interview templates
    ├── correos/                  pendientes/ (awaiting approval) and enviados/ (sent)
    ├── entrevistas/              story bank and one guide per interview
    ├── seguimiento/              postulaciones.xlsx (the tracker) and respaldos/ (backups)
    └── dashboard/                dashboard.html
```

## Configuration

### `perfil-busqueda.md` (search profile)

This is what makes the agent work for you rather than for a generic profile. It fills it in with you during setup:

- Which roles and levels you are after, and which you would accept under conditions.
- Where: city, work modes (remote, hybrid, on-site), countries, whether you would relocate.
- When a posting is a strong fit, and which warnings to always flag (language above your level, more years than you have, a mandatory degree...).
- Search terms and job boards.
- Which evidence from your CV to show depending on the company's industry.
- What is never claimed (e.g. "do not write Senior"), what is confidential and how to phrase it instead.
- Agreed answers to sensitive questions ("why are you looking to change?").

When your criteria change, tell the agent: it updates the file and records the decision with a date.

### `config.json`

Located in `datos/postulaciones/config/`. Keys are in Spanish; paths are relative to `datos/postulaciones/`.

| Key | Meaning |
|---|---|
| `remitente_nombre`, `remitente_correo` | Sender name and address. The address must be the configured Gmail account |
| `modo_envio` | `borrador` (stays in Gmail Drafts for you to send) or `envio` (sends directly) |
| `limite_diario` | Maximum emails per day, counting drafts and follow-ups |
| `pausa_entre_envios_seg` | Random pause between direct sends, in seconds |
| `dias_habiles_para_seguimiento` | Business days without a reply before suggesting a follow-up |
| `max_seguimientos` | Follow-ups per application |
| `dias_habiles_para_cerrar` | Business days after the last follow-up before suggesting "Sin respuesta" (no reply) |
| `dias_bloqueo_dominio` | Days during which no other address at an already-contacted company is emailed |
| `idiomas` | Languages you apply in, e.g. `["EN", "ES"]`. The first one is the default |
| `cv` | Per language: `archivo` (path to the PDF) and `nombre_adjunto` (the file name the company sees) |
| `firma` | Per language: the signature the script appends to every email |
| `pretension` | Salary expectation: `moneda` (currency), `periodo` (period), `neta` (the net amount you state) and `minima_neta` (your private floor, never put in an email) |
| `descuento_bruto_a_neto` | Fraction deducted from gross pay in your country (e.g. `0.25` for 25 %). `0` if it does not apply |
| `separador_miles` | Thousands separator for displaying amounts: `.` or `,` |
| `terminos_prohibidos` | Words that must never appear in an email or the attached CV |
| `rutas_prohibidas` | Path fragments a CV must never be attached from |
| `dominios_publicos` | Free email domains, exempt from the same-domain block |

## Script commands

The agent runs them for you, but they also work on their own. From the repository folder:

```bash
python .claude/skills/postulaciones/scripts/postulaciones.py estado          # status and pending actions
python .claude/skills/postulaciones/scripts/postulaciones.py sincronizar     # read Gmail: sends, replies, bounces
python .claude/skills/postulaciones/scripts/postulaciones.py etapa P-0003 "Entrevista técnica" --nota "Thursday 10:00"
python .claude/skills/postulaciones/scripts/postulaciones.py salario "USD 3,500" --bruto   # gross to net vs your expectation
python .claude/skills/postulaciones/scripts/postulaciones.py dashboard --abrir
```

`-h` lists every command. You can edit the Excel tracker by hand (Etapa, Contacto, Encaje, Puntaje, Modalidad, Enlace, Notas), but close it before using the agent. Do not touch *Estado del correo*, *Fecha de envío* or *Message-ID*: duplicate detection depends on them.

## Glossary

| Spanish | English |
|---|---|
| postulación / postulaciones | job application(s) |
| oferta | job posting |
| espontánea | unsolicited application |
| encaje (Alto, Medio, Bajo) | fit (high, medium, low) |
| puntaje | score (1 to 5) |
| seguimiento | follow-up |
| pretensión (neta, bruta) | salary expectation (net, gross) |
| **Stages:** Por enviar · Enviado · Respuesta recibida | To send · Sent · Reply received |
| Entrevista RR. HH. · Prueba técnica · Entrevista técnica · Entrevista final | HR interview · Technical test · Technical interview · Final interview |
| Oferta recibida · Aceptada · Rechazada | Offer received · Accepted · Rejected |
| Sin respuesta · Descartada · En pausa | No reply · Dropped · On hold |
| **Commands:** estado · alta · revisar · enviar · registrar-envio | status · register · review · send · log an application made elsewhere |
| sincronizar · etapa · puntaje · salario · seguimientos · no-contactar | sync Gmail · stage · score · salary · follow-ups · do-not-contact |

## Troubleshooting

| Problem | What to do |
|---|---|
| "No encuentro config/config.json" (config not found) | Run Claude Code, or the script, from your job-search folder, the one containing `datos/`. If it is your first time, run `/postulaciones` or the `iniciar` command |
| "El Excel está abierto" (the Excel file is open) | Close `postulaciones.xlsx`. If it is not open, delete the `~$postulaciones.xlsx` file in `seguimiento/` |
| Gmail rejects the sign-in | Check `GMAIL_USUARIO` and the app password in `.env`. Spaces in the 16 letters do not matter |
| CV PDFs are not generated | Install Chrome or Edge, or set the browser path in the `CHROME_PATH` environment variable |
| `sincronizar` took a newsletter for a reply | Ask the agent to fix it (it runs `etapa <ID> Enviado --anular-respuesta`) |

## Limitations

- Sending and reading replies work with Gmail. With another provider, the agent prepares the emails and you log them as sent.
- LinkedIn's public pages limit how many searches can be made in a row. Some job boards cannot be read automatically; for those, the agent asks you for screenshots.
- There is no universal ATS: the skill checks how text is extracted from your CV, but cannot guarantee it passes every filter.

## License

[MIT](LICENSE).
