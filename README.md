# Inkwell — a Django Blog

A clean, responsive blogging platform built with Django. Readers browse, search and comment on posts; registered authors write and manage their own content; admins moderate everything from the Django admin.

## Features

- **Markdown posts** — GitHub-style rendering (headings, lists, tables, quotes, images, links) with syntax-highlighted code blocks, a Write/Preview editor tab, and sanitised output
- **Public blog** — paginated home page, post detail pages, reading-time estimates
- **Search & categories** — full-text search on title/body and category filtering
- **Accounts** — registration, login and logout using Django's auth system
- **Author tools** — create, edit and delete your own posts (drafts or published); nobody else can touch them
- **Comments** — logged-in users can comment; admins can hide comments
- **Admin dashboard** — filters, search, bulk "publish" and comment moderation actions
- **AI assistant (Google Gemini, optional)** — generate an excerpt in the editor, TL;DR any post, and ask questions about a post
- **Responsive UI** — Bootstrap 5 with a custom design layer (`static/css/blog.css`)
- **Production-ready settings** — environment-driven config and HTTPS hardening when `DJANGO_DEBUG=False`
- **Tests** — model, view, permission and form coverage in `blog/tests.py`

## Tech stack

Python 3.12 · Django 6.1 · SQLite (default) · Bootstrap 5 (CDN) · Google Gemini (`google-genai`) · Python-Markdown, nh3, Pygments

## Project structure

```
config/        Project settings, root URLs, WSGI/ASGI
accounts/      Registration, login, logout
blog/          Models, views, forms, admin, tests
templates/     base.html, blog/, registration/, partials/, 404/500
static/css/    Custom stylesheet
```

## Quick start

```bash
# 1. (Optional) create a virtual environment
python -m venv .venv && source .venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Create the database tables
python manage.py migrate

# 4. Create an admin account
python manage.py createsuperuser

# 5. Run the site
python manage.py runserver
```

Open <http://127.0.0.1:8000/> for the blog and <http://127.0.0.1:8000/admin/> for the admin.

## Running tests

```bash
python manage.py test
```

## Configuration

All settings are read from environment variables (see [`.env.example`](.env.example)).

| Variable | Default | Purpose |
| --- | --- | --- |
| `DJANGO_SECRET_KEY` | insecure dev key | **Required in production.** |
| `DJANGO_DEBUG` | `True` | Set `False` in production. |
| `DJANGO_ALLOWED_HOSTS` | `localhost,127.0.0.1` | Comma-separated hostnames. |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | empty | Comma-separated origins (with `https://`). |
| `GEMINI_API_KEY` | empty | Enables AI features. Without it the AI buttons are hidden. |
| `GEMINI_MODEL` | `gemini-2.5-flash` | Gemini model name. |
| `SITE_NAME` | `Inkwell` | Brand name in the navbar, titles and footer. |
| `SITE_TAGLINE` | empty | Shown in the footer and meta description. |

## Writing posts in Markdown

Post bodies are Markdown: `# headings`, `**bold**`, `*italic*`, lists, `> quotes`, `[links](https://…)`, `![images](url)`, tables, `` `inline code` `` and fenced code blocks with a language (` ```python `) for syntax highlighting. Use the **Preview** tab in the editor to check the result. HTML in posts is sanitised, so scripts and unsafe links are removed.

## AI features

Set `GEMINI_API_KEY` (create one in [Google AI Studio](https://aistudio.google.com/app/apikey)) before starting the server:

```bash
export GEMINI_API_KEY=<your key>
python manage.py runserver
```

| Feature | Where | Who |
| --- | --- | --- |
| Generate excerpt | New/Edit post form | Logged-in users |
| TL;DR summary | Post page | Logged-in users |
| Ask AI about this post | Post page | Logged-in users |

Safeguards: the key lives only in the environment, AI endpoints are POST-only with CSRF protection, each user is limited to 20 AI requests per hour, post text is sent as data (not instructions), and AI output is rendered as plain text. Never commit your key.

## URLs

| Path | Description |
| --- | --- |
| `/` | Home, with `?q=` search and `?page=` pagination |
| `/category/<slug>/` | Posts in a category |
| `/post/<slug>/` | Post detail and comments |
| `/post/new/`, `/post/<slug>/edit/`, `/post/<slug>/delete/` | Author tools (login required) |
| `/my-posts/` | Your posts, drafts included |
| `/accounts/register/`, `/login/`, `/logout/` | Authentication |
| `/ai/excerpt/`, `/post/<slug>/ai/summary/`, `/post/<slug>/ai/ask/` | AI endpoints (POST, login required) |
| `/admin/` | Django admin |

## Deployment checklist

1. Set `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=False`, `DJANGO_ALLOWED_HOSTS` and `DJANGO_CSRF_TRUSTED_ORIGINS`.
2. Install `gunicorn` and serve `config.wsgi:application` behind a reverse proxy (Nginx, Caddy) with HTTPS.
3. Run `python manage.py collectstatic --noinput` and serve `staticfiles/` from the proxy (or add WhiteNoise).
4. Switch `DATABASES` to PostgreSQL for real traffic.
5. Run `python manage.py check --deploy` and fix any warnings.
6. Configure real email (SMTP) and regular database backups.

## Security notes

- CSRF protection on every form; logout is POST-only.
- Authors can only edit/delete their own posts (enforced in the queryset, returning 404 otherwise).
- Draft posts are visible only to their author.
- Passwords use Django's validators and hashing.
- HTTPS redirect, secure cookies and HSTS are enabled automatically when `DJANGO_DEBUG=False`.

## Roadmap ideas

Tags, markdown editor, image uploads, comment moderation queue, RSS feed, REST API.

## License

MIT — see [LICENSE](LICENSE).
