# Legal & Safety Notice — Nook

> This document exists to be transparent, not to discourage use.
> Nook is a legitimate personal archival tool. Read this once and you'll know exactly where you stand.

---

## 1. What Nook Actually Does

Nook is a Telegram bot that:

- Receives files you send it directly
- Routes them to Telegram channels **you own and control**
- Stores metadata (filename, caption, date, tags) in a local SQLite database on your server
- Retrieves files by querying that metadata

**It does not:**
- Download files to your server (uses `copy_message` — files stay on Telegram's CDN)
- Expose your files to third parties
- Upload files to any service other than your own Telegram channels
- Operate without your explicit action per file

---

## 2. Telegram Terms of Service

Nook operates within the Telegram Bot API. By running Nook, you agree to be bound by:

- [Telegram Terms of Service](https://telegram.org/tos)
- [Telegram Bot API Terms of Service](https://telegram.org/tos/bots)
- [Telegram Privacy Policy](https://telegram.org/privacy)

### What is permitted

Using a bot to copy and organise files across channels **you own** is a standard, documented use of the Telegram Bot API. Telegram provides `copy_message` and `file_id` persistence for exactly this kind of personal organisation use case.

### What is not permitted (and Nook should not be used for)

| Prohibited use | Why |
|---|---|
| Archiving content from channels you don't own | Violates Telegram ToS and copyright law |
| Running a public instance open to strangers | Creates liability for content you cannot control |
| Automated bulk ingestion / scraping | Bot abuse; Telegram will suspend the bot |
| Hosting copyright-protected material | Copyright infringement, operator liability |
| Using as a commercial CDN or storage backend | Violates Telegram's infrastructure terms |
| Circumventing Telegram's content policies | Account and bot termination |

### File ID Stability Warning

Telegram's official documentation states:

> *"file_id is unique for each individual bot and cannot be transferred from one bot to another. file_id is persistent: the same file will always have the same file_id when accessed via the same bot, however, if the file is accessed by a different bot, a different file_id will be obtained."*

Nook stores `file_id` strings, not the actual files. If Telegram's CDN expires a file, invalidates its `file_id`, or if you switch bot tokens, stored file references may break. **Nook is not a reliable backup solution.** Never use it as the sole copy of important data.

---

## 3. Copyright and Content Responsibility

**You are solely responsible for every file archived through your Nook instance.**

- Do not archive content you do not own or do not have explicit permission to reproduce
- Do not archive proprietary, confidential, or restricted material
- Do not use Nook to circumvent paywalls, DRM, or access controls
- Do not archive content that is illegal in your jurisdiction

The authors and contributors of Nook accept **no liability** for:
- Copyright infringement committed by operators or users of a Nook instance
- Content hosted in Telegram channels controlled by third parties
- Any legal action arising from how you choose to use Nook

If you are running a multi-user instance, you are the operator. Operator liability for user-generated content follows the laws of your jurisdiction (similar to a self-hosted cloud storage service).

---

## 4. Data and Privacy

Nook stores the following data locally in `storage.db`:

| Data | Where stored | Notes |
|---|---|---|
| Telegram user IDs | `users` table | Used for access control |
| Telegram usernames | `users` table | Nullable; for display only |
| File metadata | `uploads`, `upload_files` | Filename, type, size, `file_id`, date |
| Captions | `uploads` table | Text you or your users type |
| Hashtags | `tags` table | Extracted from captions |
| Channel IDs and names | `channels` table | Channels you register |

**This data never leaves your server** unless you explicitly run `/export`, which sends `storage.db` to you via Telegram.

If you run a multi-user instance, you are collecting personal data (Telegram user IDs). Depending on your jurisdiction, this may trigger obligations under privacy regulations (GDPR, CCPA, etc.). You are responsible for compliance.

---

## 5. Security Considerations

### Bot Token

Your `BOT_TOKEN` grants full control of your bot. Treat it like a password:

- Never commit `.env` to version control (`.gitignore` covers this)
- Rotate the token via [@BotFather](https://t.me/botfather) immediately if compromised
- Do not share the token with anyone

### Admin ID

`ADMIN_IDS` in `.env` controls who has unrestricted access to your bot. Set this to your own Telegram user ID only, unless you explicitly trust co-admins.

### Database

`storage.db` contains metadata for everything archived. Protect it:

- Do not expose it via a web server
- Back it up regularly (or use `/export` to send it to yourself)
- Restrict file system permissions to the user running the bot

### Multi-user Instances

If you add other users via `/adduser`, they can:
- Upload files to shared channels
- Search all shared channel content
- Delete and edit their own uploads

They **cannot** access other users' private channels or delete others' uploads. This is enforced at the SQL query level.

---

## 6. No Warranty

Nook is provided **"as is"**, without warranty of any kind, express or implied, including but not limited to:

- Warranties of merchantability
- Fitness for a particular purpose
- Non-infringement
- Uninterrupted or error-free operation
- Data integrity or permanence

The authors and contributors shall not be liable for any claim, damages, or other liability — whether in contract, tort, or otherwise — arising from, out of, or in connection with the software or the use of the software.

---

## 7. Safe Usage Summary

Follow these principles and you will have no issues:

1. **Run it for yourself** — or a small group of people you know personally
2. **Only archive files you own** or have explicit permission to copy
3. **Keep your bot private** — do not advertise a public instance
4. **Protect your `.env`** — never commit it, never share the token
5. **Do not rely on Nook as a backup** — `file_id` references can expire
6. **Back up `storage.db`** regularly using `/export`
7. **Stay within reasonable volume** — Nook is a personal tool, not a CDN
8. **Check your local laws** — particularly if running a multi-user instance

---

## 8. License

Nook is released under the [MIT License](./LICENSE).

MIT means:
- You can use, copy, modify, merge, publish, distribute, sublicense, and sell copies
- You must include the original copyright notice and license text in distributions
- The software is provided without warranty — the authors are not liable

The MIT license covers the **code**. It does not grant you any rights over Telegram's platform, API, or infrastructure. Your use of Telegram remains governed by Telegram's own terms.

---

## 9. Reporting Security Issues

If you discover a security vulnerability in Nook's code:

- **Do not** open a public GitHub issue
- Contact the maintainer directly via [GitHub](https://github.com/ansonjaison) or Telegram bot [@AnsonJaison_bot](https://t.me/AnsonJaison_bot)
- Include a description of the vulnerability, steps to reproduce, and potential impact
- Allow reasonable time for a fix before any public disclosure

---

*Last updated: May 2026*
*Maintainer: Anson Mathew Jaison — [anson.is-a.dev](https://anson.is-a.dev) — [@AnsonJaison_bot](https://t.me/AnsonJaison_bot)*
