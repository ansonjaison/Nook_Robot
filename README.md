# Nook

![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?style=flat-square&logo=python&logoColor=white)
![python-telegram-bot](https://img.shields.io/badge/python--telegram--bot-22.x-2CA5E0?style=flat-square&logo=telegram&logoColor=white)
![Database](https://img.shields.io/badge/Database-SQLite-003B57?style=flat-square&logo=sqlite&logoColor=white)
![Status](https://img.shields.io/badge/Status-Educational%20Project-orange?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)

![Nook cover](http://nookbot.vercel.app/assets/Nook-Robot-Telegram.jpeg)

> A Telegram-native personal and collaborative archival vault.

Nook transforms Telegram into a structured, searchable, permission-aware file archive. Instead of losing documents in chat history or maintaining complex cloud folder hierarchies, Nook lets you upload files directly inside Telegram, route them to organised channels, and retrieve them instantly through keyword search — without ever leaving the app.

---

## ⚠️ Educational Use & Legal Disclaimer

> **This project is intended for educational and personal research purposes only.**
> It was built to explore bot architecture, SQLite data modelling, async Python, and the Telegram Bot API — not as a production file-hosting service.

### Telegram Terms of Service

Using Telegram's infrastructure as a file archive sits in a legal grey area. Before running this bot, be aware of the following:

| Risk | Detail |
|---|---|
| **Bot suspension** | Telegram may restrict or ban bots it determines are being used to store large volumes of files at scale. There is no explicit API-level guarantee of file permanence. |
| **No data guarantee** | Files are stored as Telegram `file_id` references. Telegram can expire or invalidate `file_id`s without notice. There is no backup mechanism. |
| **Copyright** | Telegram's ToS prohibits violating copyright and intellectual property rights. Do not archive files you do not own or have explicit permission to store. |
| **Spam / abuse** | Do not use Nook to store or distribute illegal content. Telegram's ToS prohibits illegal pornographic content, harmful misinformation, and content that promotes violence. |
| **Account responsibility** | The bot owner is responsible for all content routed through their bot and archive channels. |

Telegram's published Terms of Service are available at [telegram.org/tos](https://telegram.org/tos). The Bot API additional terms are at [core.telegram.org/bots](https://core.telegram.org/bots).

> **The authors of Nook accept no liability for misuse, account suspension, data loss, or any other consequence arising from running this software. Use it responsibly, at your own risk, and at personal or small-team scale only.**

---


## Table of Contents

- [What Is Nook?](#what-is-nook)
- [Why Nook?](#why-nook)
- [Feature Overview](#feature-overview)
- [Architecture](#architecture)
  - [High-Level Flow](#high-level-flow)
  - [Layer Breakdown](#layer-breakdown)
  - [Directory Structure](#directory-structure)
- [Database Design](#database-design)
- [Permission Model](#permission-model)
- [Channel Model](#channel-model)
- [Upload Flow](#upload-flow)
  - [Caption Prompt](#caption-prompt)
  - [Single File Upload](#single-file-upload)
  - [Album Upload](#album-upload)
- [Search System](#search-system)
  - [Basic Search](#basic-search)
  - [Filter Reference](#filter-reference)
  - [Tag System](#tag-system)
- [Result Info Cards](#result-info-cards)
- [Command Reference](#command-reference)
  - [User Commands](#user-commands)
  - [Admin Commands](#admin-commands)
- [Middleware](#middleware)
- [Configuration](#configuration)
- [Setup & Running](#setup--running)
  - [Prerequisites](#prerequisites)
  - [Installation](#installation)
  - [Environment Variables](#environment-variables)
  - [Running the Bot](#running-the-bot)
  - [Setting Up Channels](#setting-up-channels)
- [Deploy Your Own Instance](#deploy-your-own-instance)
- [Project Structure (Annotated)](#project-structure-annotated)
- [Design Philosophy](#design-philosophy)
- [Roadmap](#roadmap)
- [Contributing](#contributing)
- [Legal & Safety Notice](#legal--safety-notice)

---

## What Is Nook?

Nook is a Telegram bot that acts as a structured file archive layered on top of Telegram's own infrastructure. You send it a file (document, photo, or video), optionally add a caption, choose a destination channel, and Nook copies the file to that channel while recording searchable metadata in a local SQLite database. Later, you retrieve it via `/find`, browse recent uploads with `/recent`, or search by hashtag with `/findtag`.

> **Before deploying:** Read [LEGAL.md](./LEGAL.md) for Telegram ToS compliance, copyright responsibility, data privacy, and the full no-warranty disclaimer. The short version: run Nook for yourself or a small trusted group, only archive files you own, and never use it as a sole backup.

---

## Why Nook?

Telegram already gives you unlimited cloud storage, fast CDN, persistent file storage, cross-device sync, and native authentication. What Telegram lacks is **structure**. Files vanish into chat history. There is no way to search by type, date, or ownership. Nook fills that gap by adding:

- **Organised routing** — files go to named channels, not a random chat
- **Searchable metadata** — keyword, type, date, channel, and tag filters
- **Ownership and visibility** — private vaults and shared archives coexist safely
- **Instant retrieval** — results delivered as real Telegram messages

---

## Feature Overview

| Feature | Status |
|---|---|
| Document upload (any file type) | ✅ |
| Photo upload | ✅ |
| Video upload | ✅ |
| Album / media group upload | ✅ |
| Caption prompt when no caption provided | ✅ |
| Caption visible in archive channel | ✅ |
| Common caption for entire album | ✅ |
| Channel selection via inline keyboard | ✅ |
| Shared channels (all users) | ✅ |
| Private channels (owner only) | ✅ |
| Bot admin validation before channel registration | ✅ |
| Duplicate channel registration guard | ✅ |
| Session overwrite warning | ✅ |
| Session TTL (10 min auto-expiry) | ✅ |
| Keyword search (`/find`) | ✅ |
| File type filter (`--type`) | ✅ |
| Channel filter (`--channel`) | ✅ |
| Date range filter (`--from`, `--to`) | ✅ |
| Sort order filter (`--sort`) | ✅ |
| Ownership filter (`--mine`, `--shared`) | ✅ |
| Paginated search results | ✅ |
| Colon-safe pagination (query preserved across pages) | ✅ |
| Hashtag auto-extraction from captions | ✅ |
| Manual tagging (`/tag`) | ✅ |
| Tag-based retrieval (`/findtag`) | ✅ |
| Duplicate tag prevention (DB-level UNIQUE index) | ✅ |
| Result info cards (filename, channel, date, ID, caption) | ✅ |
| Command-based deletion (`/delete` reply command) | ✅ |
| Ownership-verified deletion | ✅ |
| Hyperlinked filename in `/delete` confirmation (links to archived message) | ✅ |
| Caption editing (`/edit` reply command) | ✅ |
| `/edit` updates caption in both the DB and the Telegram archive channel | ✅ |
| Archive channel message cleanup on delete | ✅ |
| Config-success message sent to channel on registration | ✅ |
| Idle / unknown text gets a funny bot reply | ✅ |
| Recent uploads (`/recent [N]`) | ✅ |
| Admin user management | ✅ |
| Admin stats with file size totals | ✅ |
| Admin database export via `/export` (SQLite backup API — always consistent) | ✅ |
| Auth middleware (allowlist enforcement) | ✅ |
| Rate limiting (15 req/min per user) | ✅ |
| Structured logging to file | ✅ |
| Thread-safe database operations | ✅ |

---

## Architecture

### High-Level Flow

```
User sends file / command
        │
        ▼
  Telegram Bot API
        │
        ▼
  Middleware Stack
  ┌──────────────────┐
  │  require_auth    │  ← Allowlist check
  │  rate_limit      │  ← 15 req/min per user
  │  log_update      │  ← Structured log entry
  └──────────────────┘
        │
        ▼
    Handler
  (handlers/)
        │
        ├── Caption prompt? (if no caption)
        ├── Channel selection keyboard
        │
        ▼
    Service
  (services/)
        │
        ├── copy_message() → Telegram archive channel
        ├── Injects caption into copied message
        │
        ▼
   Repository
  (database/)
        │
        └── SQLite (storage.db)
```

### Layer Breakdown

**Handlers** (`handlers/`) — Receive raw Telegram updates. Input validation, session management, delegation to services. Never touch the database directly.

**Services** (`services/`) — Business logic. Coordinate between Telegram API and the database layer. Each function is a single focused operation.

**Repositories** (`database/`) — Pure database abstraction. Each function opens its own cursor, executes one operation, and commits.

**Callbacks** (`callbacks/`) — Handle inline keyboard button presses. Read session state, delegate to services, clean up.

**Keyboards** (`keyboards/`) — Build `InlineKeyboardMarkup` objects. Purely presentational.

**Middleware** (`middleware/`) — Async decorator functions applied to every handler.

**Cache** (`cache/`) — In-memory Python dicts: `sessions.py` (upload sessions with TTL timestamps), `media_groups.py` (album buffer).

**Core** (`core/`) — Logger, constants, permission helpers, validators, result card renderer.

**Models** (`models/`) — Typed dataclasses and enums.

### Directory Structure

```
Nook/
│
├── bot.py                      # Entry point — handler registration, polling
├── config.py                   # BOT_TOKEN and ADMIN_IDS from .env
│
├── handlers/
│   ├── common.py               # /start, /help, /recent [N]
│   ├── uploads.py              # Document, photo, video, album handlers
│   ├── text_input.py           # Caption text capture + /edit caption prompt
│   ├── file_commands.py        # /delete and /edit reply-based commands
│   ├── search.py               # /find with full filter parsing
│   ├── tags.py                 # /tag, /findtag
│   ├── channels.py             # /channels, /addprivatechannel
│   ├── admin.py                # /addsharedchannel, /adduser, /removeuser, /users, /export
│   └── stats.py                # /stats
│
├── services/
│   ├── upload_service.py       # File copy + metadata (doc/photo/video/album)
│   ├── search_service.py       # Paginated search wrapper
│   ├── channel_service.py      # Channel CRUD, returns status tuples
│   ├── user_service.py         # ensure_user_exists
│   ├── media_group_service.py  # Album buffer management
│   ├── session_service.py      # Session TTL: set/get/clear
│   └── pagination_service.py   # Offset calculation
│
├── database/
│   ├── connection.py           # get_cursor() factory (thread-safe)
│   ├── schema.py               # Table creation + UNIQUE index on tags
│   ├── users_repo.py
│   ├── channels_repo.py        # Returns (success, error) tuple
│   ├── uploads_repo.py         # search, recent, get_by_id, delete, update_caption
│   ├── stats_repo.py
│   └── tags_repo.py            # INSERT OR IGNORE, tag search
│
├── callbacks/
│   ├── upload_callbacks.py     # caption:add/skip + upload_channel: selection
│   ├── pagination_callbacks.py # page: navigation
│   └── confirm_callbacks.py    # confirm_delete: Yes/No inline confirmation
│
├── keyboards/
│   ├── channel_keyboard.py
│   ├── caption_keyboard.py     # "Add Caption" / "Skip" prompt
│   ├── pagination_keyboard.py  # Prev/Next with JSON-encoded filter state
│   └── admin_keyboard.py
│
├── middleware/
│   ├── auth.py                 # @require_auth
│   ├── rate_limit.py           # @rate_limit (15/min sliding window)
│   └── logging.py              # @log_update
│
├── cache/
│   ├── sessions.py             # upload_sessions dict with TTL timestamps
│   └── media_groups.py         # media_group_cache dict
│
├── core/
│   ├── logger.py               # Auto-creates logs/ dir, writes bot.log
│   ├── constants.py
│   ├── permissions.py          # is_admin(), is_allowed()
│   ├── validators.py
│   ├── helpers.py              # format_datetime(), safe_username()
│   └── result_card.py          # send_result_info_card() async helper
│
├── models/
│   ├── enums.py
│   ├── user.py
│   ├── channel.py
│   └── upload.py
│
└── logs/                       # Auto-created at startup
    └── bot.log
```

---

## Database Design

Nook uses SQLite (`storage.db`), created automatically on first run.

### `users`

| Column | Type | Notes |
|---|---|---|
| `id` | INTEGER PK | Internal ID |
| `telegram_user_id` | INTEGER UNIQUE | Telegram numeric ID |
| `username` | TEXT | @username (nullable) |
| `role` | TEXT | `'admin'` or `'user'` |
| `created_at` | TIMESTAMP | Auto |

### `channels`

| Column | Type | Notes |
|---|---|---|
| `id` | INTEGER PK | |
| `name` | TEXT | Display name |
| `telegram_channel_id` | INTEGER UNIQUE | Telegram channel ID (starts with -100) |
| `channel_type` | TEXT | `'system'` (shared) or `'user'` (private) |
| `visibility` | TEXT | `'shared'` or `'private'` |
| `owner_user_id` | INTEGER | Nullable for shared channels |
| `created_by_admin` | INTEGER | `1` if created by admin |

### `uploads`

| Column | Type | Notes |
|---|---|---|
| `id` | INTEGER PK | Shown in result info cards for `/tag` |
| `user_id` | INTEGER | Uploader's Telegram ID |
| `channel_id` | INTEGER | FK → channels |
| `caption` | TEXT | Caption as stored in DB (and set in archive channel) |
| `file_type` | TEXT | `'document'`, `'photo'`, `'video'` |
| `telegram_message_id` | INTEGER | Message in archive channel |
| `media_group_id` | TEXT | Album ID from Telegram (nullable) |

### `upload_files`

| Column | Type | Notes |
|---|---|---|
| `id` | INTEGER PK | |
| `upload_id` | INTEGER | FK → uploads |
| `filename` | TEXT | Original or synthetic (`photo_<id>.jpg`) |
| `telegram_file_id` | TEXT | Telegram's persistent file ID |
| `mime_type` | TEXT | |
| `file_size` | INTEGER | Bytes |

### `tags`

| Column | Type | Notes |
|---|---|---|
| `id` | INTEGER PK | |
| `upload_id` | INTEGER | FK → uploads |
| `tag` | TEXT | Lowercase hashtag e.g. `#passport` |

`UNIQUE INDEX idx_tags_unique ON tags(upload_id, tag)` — prevents duplicate tags, applied to both new and existing databases.

---

## Permission Model

### Roles

**Admin** — Defined via `ADMIN_IDS` in `.env`. Never needs to be added via `/adduser`. Can access all uploads, manage users, create shared channels, view stats.

**User** — Must be added by an admin via `/adduser`. Can upload, search, manage their own private channels, delete their own uploads.

### Access Check Flow (every handler)

```
is_admin(user_id)               → True  → Allow
        │ False
        ▼
get_user_by_telegram_id(user_id) → found → Allow
                                 → not found → Reject with message
```

---

## Channel Model

### Shared Channels

Created by admins via `/addsharedchannel`. Visible to all users in channel selection and search. Nook validates that the bot has admin permission in the channel before registering it.

### Private Channels

Created by users via `/addprivatechannel`. Only accessible to the owner and admins. Bot admin validation is also enforced here.

---

## Upload Flow

### Caption Prompt

Every file upload goes through this flow:

```
File sent to bot (no caption)
        │
        ▼
"No caption provided. Add one?"
[✏️ Add Caption]  [⏭ Skip]
        │                │
        ▼                ▼
"Type your caption:"   Channel keyboard
        │
   User types text
        │
        ▼
'Caption set to "...". Choose channel:'
[channel keyboard shown in same message]
```

If the file **already has a caption** (typed directly in Telegram before sending), the prompt is skipped and the channel keyboard is shown immediately.

### Single File Upload

```
1. User sends document / photo / video
2. Middleware: auth → rate limit → log
3. If existing session: warn "previous upload replaced"
4. Session stored with TTL timestamp
5. Caption prompt or channel selection (depending on caption presence)
6. User taps channel button
7. bot.copy_message() with caption= override → archive channel
8. DB: uploads + upload_files + tags rows inserted
9. Session cleared
10. Confirmation: "Saved to <channel>."
```

**Key detail:** `copy_message` is called with `caption=caption_text` so the caption the user typed in the bot chat appears on the message in the archive channel — not just in the database.

### Album Upload

Telegram sends album photos/videos as separate messages sharing a `media_group_id`. Nook handles this with an asyncio buffering strategy — **no APScheduler or job-queue required**.

```
1. First photo/video of album arrives
2. Item added to media_group_cache[media_group_id]
3. asyncio.create_task() schedules _process_media_group_after_delay()
   (task is deduplicated by media_group_id — only one task per album)
4. Remaining items arrive and append to cache (within ~300ms)
5. After 2-second sleep, task wakes:
   a. Collects all buffered items
   b. Finds first non-empty caption across items (common caption)
   c. Stores session with mode="media_group"
   d. If no caption found: shows caption prompt
   e. If caption found: shows channel keyboard directly
6. User selects channel
7. Each album item copied individually to archive channel
   - All items receive the common_caption via copy_message(caption=)
   - Each item = separate uploads + upload_files + tags rows
   - All rows share the same media_group_id
8. Confirmation: "Album of N file(s) saved to <channel>."
```

**Why individual copies instead of forwarding the album as a group?** The Telegram Bot API does not support copying or forwarding media groups programmatically in a single call. Each item is archived as an individually searchable and retrievable file.

---

## Search System

### Basic Search

```
/find <query>
```

Searches `upload_files.filename` and `uploads.caption` using SQL `LIKE`. Results visible to the calling user (own uploads + all shared channel uploads). No args → shows 5 most recent uploads.

### Filter Reference

```
/find <query> [--type TYPE] [--channel NAME] [--from DATE] [--to DATE] [--sort ORDER] [--mine|--shared]
```

| Flag | Values | Description |
|---|---|---|
| `--type` | `document`, `photo`, `video` | File type filter |
| `--channel` | Partial name | Case-insensitive channel name match |
| `--from` | `YYYY-MM-DD` | Earliest upload date (inclusive) |
| `--to` | `YYYY-MM-DD` | Latest upload date (inclusive) |
| `--sort` | `newest` (default), `oldest`, `largest` | Result ordering |
| `--mine` | flag | Only your own uploads |
| `--shared` | flag | Only shared channel uploads |

**Pagination:** Results are paginated (5 per page). The Prev/Next buttons encode both the query and all active filters as a JSON payload in callback data — so filters survive page navigation even if the query contains colons or special characters.

**Examples:**
```
/find receipt --from 2025-01-01 --to 2025-03-31
/find --type photo --channel family --sort newest
/find insurance --mine
/find                          ← shows recent uploads
```

### Tag System

**Auto-extraction:** Every caption is scanned for `#hashtags` at upload time. Tags are stored automatically — no extra steps needed.

**Manual tagging:**
```
/tag <upload_id> #tag1 #tag2
```
The upload ID is shown on the info card beneath every search result.

**Tag search:**
```
/findtag #tag        ← # is optional
```
Returns all visible uploads tagged with that hashtag.

Tags are deduplicated at the database level via a `UNIQUE INDEX` — calling `/tag` with an existing tag is safe and idempotent.

---

## Result Info Cards

After every forwarded file in `/find`, `/recent`, `/findtag`, and paginated results, Nook sends a small info card:

```
filename.pdf
📁 Family Docs  •  🕐 15 Jan 2025 10:30 AM
ID: #42
💬 my caption text

↩️ Reply to this card: /delete or /edit [caption]
```

- **Filename** — original name or synthetic (`photo_<id>.jpg` for photos)
- **Channel** — archive channel name
- **Date** — formatted upload timestamp
- **ID** — the upload's database ID, used with `/tag <id> #tags`
- **Caption** — shown inline if one exists
- **Hint** — reminds the user to reply with `/delete` or `/edit`

### Delete Flow (`/delete`)

1. Run `/find` or `/recent` — each result shows a forwarded file + info card
2. **Swipe-to-reply** on either the **file message** or the **info card** below it
3. Send `/delete`
4. Bot resolves the upload ID (from the file's `file_id` or the card's `ID: #n`), verifies ownership
5. Sends a **Yes / Cancel** inline confirmation prompt — the filename in the prompt is a **clickable hyperlink** (`t.me/c/…`) that jumps directly to the archived message in the channel
6. On Yes:
   - Cascade delete: `tags` → `upload_files` → `uploads`
   - `bot.delete_message(archive_channel_id, message_id)` — silent fail if bot lacks permission
7. On Cancel — prompt dismissed, nothing changed

> ⛔ Unauthorised users (not owner, not admin) are rejected at step 4.

### Edit Caption Flow (`/edit`)

1. **Swipe-to-reply** on the info card for the file you want to update
2. Send `/edit New caption text here` — caption updated immediately in both the database **and** the actual message in the archive Telegram channel
3. Or send just `/edit` — bot prompts "Send the new caption:", captures your next plain-text message and applies the same dual update

> Both `/delete` and `/edit` resolve the target upload by parsing the `ID: #n` field in the quoted info card, or by matching the `file_id` of the replied-to media message.

---

## Command Reference

### User Commands

| Command | Description |
|---|---|
| `/start` | Register and get a welcome message |
| `/help` | All commands (admin section shown only to admins) |
| `/find [query] [filters]` | Search. No args shows recent uploads |
| `/recent [N]` | N most recent uploads (1–20, default 5) |
| `/findtag #tag` | Search by hashtag |
| `/tag <id> #tag1 ...` | Attach tags to an upload by ID |
| `/channels` | List available channels |
| `/addprivatechannel <name> <id>` | Register your own private channel |
| `/delete` | Reply to a file or its info card, then send /delete |
| `/edit [caption]` | ↩️ Reply to an info card → update or add caption |

### Admin Commands

| Command | Description |
|---|---|
| `/addsharedchannel <name> <id>` | Add a shared channel (validates bot is admin; posts config-success to channel) |
| `/adduser <user_id> [username]` | Grant access |
| `/removeuser <user_id>` | Revoke access |
| `/users` | List all registered users |
| `/stats` | Total uploads, users, channels, file size |
| `/export` | Send a clean `storage.db` snapshot via Telegram (uses SQLite backup API; admin only) |

---

## Middleware

All handlers use three async decorator layers applied in order:

### `@require_auth`
Checks every update (message or callback) against the allowlist before the handler body runs. Non-allowed users receive a clear rejection.

### `@rate_limit`
Sliding-window limiter: 15 handler calls per 60-second window, per user. In-memory timestamps dict — no database overhead.

### `@log_update`
Logs every invocation to `logs/bot.log`:
```
2025-01-15 14:23:01 | INFO | [find_command] user=123456 (@alice) | message: /find passport --type photo
```

---

## Configuration

### `.env` file

Copy the included template and fill in your values:

```bash
cp .env.example .env
```

```env
BOT_TOKEN=your_telegram_bot_token_here
ADMIN_IDS=123456789,987654321
```

| Variable | Required | Description |
|---|---|---|
| `BOT_TOKEN` | Yes | Token from @BotFather |
| `ADMIN_IDS` | Yes | Comma-separated Telegram user IDs with admin access |

---

## Setup & Running

### Prerequisites

- Python 3.8+
- A Telegram bot token from [@BotFather](https://t.me/BotFather)
- At least one Telegram channel with the bot added as admin

### Installation

```bash
git clone https://github.com/ansonjaison/Nook_Robot.git
cd Nook_Robot

python -m venv venv
source venv/bin/activate      # Linux/macOS
venv\Scripts\activate         # Windows

pip install -r requirements.txt
```

> **Note:** No `python-telegram-bot[job-queue]` or APScheduler required. Album buffering uses native `asyncio.create_task()`.

### Environment Variables

```bash
cp .env.example .env
# Open .env and fill in BOT_TOKEN and ADMIN_IDS
```

### Running the Bot

```bash
python bot.py
```

First run automatically:
1. Creates `logs/` directory
2. Initialises `storage.db` with all tables and indexes
3. Starts polling for Telegram updates

### Setting Up Channels

**Shared channel (admin only):**
1. Create or use an existing Telegram channel
2. Add the Nook bot as **admin** in channel settings
3. Get the channel ID (forward any message to [@userinfobot](https://t.me/userinfobot))
4. Run: `/addsharedchannel FamilyDocs -1001234567890`
5. ✅ Nook posts a **configuration confirmation message** directly to the channel to verify connectivity

**Private channel (any user):**
1. Create a private Telegram channel
2. Add Nook bot as admin
3. Run: `/addprivatechannel MyVault -1009876543210`
4. ✅ Nook posts a **configuration confirmation message** to the channel

Channel IDs always start with `-100`.

---

## Deploy Your Own Instance

Nook is fully self-hostable. The live `@Nook_Robot` is admin-controlled (invite-only), but anyone can clone the repo and run their own private vault.

### Step 1 — Create a Telegram Bot

1. Open [@BotFather](https://t.me/BotFather) on Telegram
2. Send `/newbot` and follow the prompts
3. Copy the `BOT_TOKEN` you receive

### Step 2 — Get Your User ID & Channel IDs

- **Your User ID** — Forward any message to [@userinfobot](https://t.me/userinfobot). Your numeric ID is shown.
- **Channel ID** — Create a Telegram channel, add your bot as admin, then forward any message from the channel to @userinfobot. The channel's numeric ID (starts with `-100`) is shown.

### Step 3 — Clone & Install

```bash
git clone https://github.com/ansonjaison/Nook_Robot
cd Nook_Robot

python -m venv venv
source venv/bin/activate      # Linux/macOS
venv\Scripts\activate         # Windows

pip install python-telegram-bot python-dotenv
```

### Step 4 — Configure Environment

```bash
cp .env.example .env
```

Edit `.env`:

```env
BOT_TOKEN=your_bot_token_here
ADMIN_IDS=your_telegram_user_id
```

`ADMIN_IDS` accepts a comma-separated list for multiple admins: `ADMIN_IDS=111111,222222`

### Step 5 — Run or Deploy

**Local (development):**
```bash
python bot.py
```
> ⚠️ The bot goes offline when your machine is off. Use a server for 24/7 uptime.

**Production options:**
- **VPS** (DigitalOcean, Hetzner, Linode) — run as a `systemd` service
- **Railway** — connect the repo, set env vars in the dashboard, deploy
- **Render** — free tier background worker; set env vars in dashboard

`storage.db` is created automatically on first run in the project root.

### Step 6 — Register Channel & Add Users

**Register your archive channel (as admin):**
```
/addsharedchannel FamilyDocs -1001234567890
```

**Grant access to family or team members:**
```
/adduser 987654321
```

Users can also register their own private channels with `/addprivatechannel`.

### Migrating Servers

When moving from one server to another:

1. Send `/export` as admin — the bot sends your `storage.db` directly to you in Telegram
2. Download the file and place it in the root of your new server alongside `.env`
3. Start the bot — all users, channels, uploads, and tags are preserved

No schema changes or migrations required.

---

## Project Structure (Annotated)

```
services/upload_service.py
│  process_single_upload() calls bot.copy_message() with
│  caption=caption_text to inject the user's caption into
│  the archive channel message — not just the DB.
│
│  process_media_group_upload(items, target_channel, common_caption)
│  applies common_caption to every item's copy_message and DB row,
│  making all album items searchable by the shared caption and tags.

handlers/uploads.py
│  _process_media_group_after_delay() is an asyncio coroutine
│  scheduled via asyncio.create_task() + asyncio.sleep(2).
│  No APScheduler needed. _scheduled_media_groups set prevents
│  duplicate tasks per album (deduplication by media_group_id).

handlers/text_input.py
│  MessageHandler(filters.TEXT & ~filters.COMMAND).
│  Handles two wait-states:
│  • "awaiting_caption_text"  — new upload caption flow.
│  • "awaiting_edit_caption"  — /edit without inline args; bot
│    asked "Send the new caption:", this captures the reply,
│    calls update_upload_caption(), then _apply_channel_caption_edit()
│    to patch the message in the archive channel, then clears session.
│  Any other plain text (no active session) → funny idle reply
│  chosen by message_id % 10 from a rotating list of 10 responses.

handlers/file_commands.py
│  /delete — reads upload ID from the replied-to info card text
│  (regex on "ID: #<n>") or falls back to file_id lookup. Checks
│  ownership, then sends Yes/Cancel prompt with the filename rendered
│  as a clickable t.me/c/<id>/<msg_id> hyperlink (HTML parse mode).
│  /edit   — same reply resolution; if args given, updates caption
│  in DB then calls bot.edit_message_caption() on the archive channel
│  message immediately. If no args, sets session status to
│  "awaiting_edit_caption" (storing channel coords) for text_input.py.
│  _build_message_link() — constructs t.me deep link from channel ID.
│  _apply_channel_caption_edit() — async helper; wraps
│  bot.edit_message_caption() in try/except (silent on failure).

callbacks/confirm_callbacks.py
│  Callback pattern: confirm_delete:<upload_id> | confirm_delete:cancel
│  Re-verifies ownership on ✅ Yes before executing cascade delete
│  + archive channel cleanup. Removes confirmation buttons on both
│  outcomes.

database/uploads_repo.py
│  update_upload_caption(upload_id, new_caption) — UPDATE uploads
│  SET caption = ? WHERE id = ?, commits, returns rowcount > 0.
│  get_upload_by_channel_message_id(channel_id, message_id) —
│  joins uploads + channels + upload_files to resolve an upload
│  from its archive channel coordinates (used as fallback lookup).

callbacks/pagination_callbacks.py
│  Callback data format: page:<page>:<json_payload>
│  JSON payload = {"q": query, "f": filters}
│  Splitting with maxsplit=2 — page is always at [1], JSON at [2].
│  Queries containing colons never corrupt the page number.

database/channels_repo.py
│  create_channel() wraps INSERT in try/except IntegrityError.
│  Returns (True, None) on success, (False, "already_registered")
│  on duplicate telegram_channel_id. Both channel handlers check
│  this and show a user-friendly message instead of crashing.

database/schema.py
│  CREATE UNIQUE INDEX IF NOT EXISTS idx_tags_unique
│  ON tags(upload_id, tag)
│  Applied on every startup — works on existing databases without
│  a destructive migration.

services/session_service.py
│  get_session() evicts expired sessions lazily (on access).
│  Sessions older than 10 minutes return None and are deleted.
│  No background job needed — lazy eviction is sufficient.
```

---

## Design Philosophy

**Telegram as infrastructure, not a workaround.** Files are never downloaded to the bot's server. `copy_message` routes files channel-to-channel entirely within Telegram's CDN.

**Zero unnecessary dependencies.** Album buffering uses `asyncio.create_task()` — no APScheduler, no job queue extras. The only required packages are `python-telegram-bot` and `python-dotenv`.

**Permissioned, not just stored.** Every search query enforces visibility at the SQL level — `WHERE channels.visibility = 'shared' OR uploads.user_id = ?`. Private files are inaccessible to other users at the query layer, not by convention.

**Captions are first-class citizens.** A caption typed via the bot's prompt is injected into the archive channel message via `copy_message(caption=)` — so the file in the archive channel is self-contained and readable without the database.

---

## Roadmap

- **PostgreSQL migration** — for multi-instance deployments
- **Redis session store** — replace in-memory dict for multi-process setups
- **Docker + CI/CD** — deployment automation
- ~~**Export**~~ — ✅ `/export` command sends `storage.db` directly in Telegram (admin only)
- **Channel quota display** — show storage used per channel in `/stats`

---

## Contributing

Contributions are welcome. Nook is intentionally small — pull requests that keep it focused and dependency-light are preferred.

**Quick start:**
```bash
git clone https://github.com/YOUR_USERNAME/Nook_Robot.git
git checkout -b feat/your-feature
# make changes
git commit -m "feat: describe your change"
git push origin feat/your-feature
# open a Pull Request against main
```

See **[CONTRIBUTING.md](./CONTRIBUTING.md)** for the full guide covering:
- Development setup and environment configuration
- Branch and commit message conventions
- Code style rules (async-first, no print statements, type hints)
- How to report bugs and request features
- Pull request checklist

---

## Legal & Safety Notice

Nook is an educational, self-hosted personal archival tool. It is **not** a commercial product and should not be operated as a public service.

### Safe usage rules

| Rule | Detail |
|---|---|
| Archive only files you own | Do not copy content from channels or chats you do not control |
| Keep your instance private | Do not open registration to strangers |
| Do not rely on Nook as a backup | Telegram `file_id` references can expire without notice |
| Protect your bot token | Never commit `.env`; rotate via @BotFather if compromised |
| Stay within reasonable volume | Nook is a personal tool, not a CDN |
| Back up `storage.db` regularly | Use `/export` to send the database to yourself in Telegram |
| Check local privacy laws | If running multi-user, you collect Telegram user IDs (personal data) |
| No copyright-protected content | You are the operator and bear full responsibility |

### No warranty

Nook is provided **"as is"** without warranty of any kind. The authors accept no liability for data loss, bot suspension, Telegram account bans, or any legal action arising from your use of this software.

For the full legal document covering Telegram ToS compliance, copyright law, data privacy, security hardening, and the complete no-warranty clause, read **[LEGAL.md](./LEGAL.md)**.

---

*Built by [Anson Jaison](https://anson.is-a.dev) &middot; [nookbot.vercel.app](https://nookbot.vercel.app/) &middot; [GitHub](https://github.com/ansonjaison/Nook_Robot) &middot; MIT License &middot; [LEGAL.md](./LEGAL.md)*

*Contact: [@AnsonJaison_bot](https://t.me/AnsonJaison_bot)*
