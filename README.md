# BuildSignals

BuildSignals is an early-stage FastAPI project for blog posts about AI,
agentic AI, software testing, and other technology topics.

## Current functionality

- `GET /` and `GET /posts` render an HTML page listing posts stored in SQLite.
- The post page uses a shared, responsive Jinja2 layout with navigation,
  a sidebar, and a footer. Each post is displayed as a card with its profile
  image, title, author, content, and date posted.
- `GET /posts/{post_id}` renders an individual database-backed post page.
- `GET /users/{user_id}/posts` renders a page listing posts by one user, with
  links to each post and the author's profile page.
- The layout includes a light, dark, and automatic theme selector that saves
  the selected mode in the browser.
- Static assets, including the stylesheet, profile image, icons, and web app
  manifest, are served from `/static`.
- `GET /api/posts` returns posts from SQLite, and `GET /api/post/{post_id}`
  returns one post. Unknown post IDs return a 404 response.
- `GET /api/users/{user_id}` returns a user, and
  `GET /api/users/{user_id}/posts` returns that user's posts. Unknown user IDs
  return a 404 response.
- `POST /api/posts` creates a database-backed post associated with an existing
  user.
- `POST /api/users` registers users in SQLite and rejects duplicate usernames
  and email addresses.
- Error responses for browser pages use a shared HTML error template and keep
  the original HTTP status code. API errors return JSON with a `detail` field;
  API validation errors use status 422 and include validation details, while
  browser validation errors show a friendly message.
- Interactive API documentation is available at `/docs`.

Posts and users are stored in the local SQLite database. Login, editing posts,
and deleting posts are not yet implemented.

## Planned functionality

- Log in to a user account.
- Edit and delete blog posts.

## Getting started

Requirements: Python 3.12 or newer and [uv](https://docs.astral.sh/uv/).

Install dependencies from the lockfile:

```powershell
uv sync --locked
```

Start the development server from the project root:

```powershell
uv run fastapi dev main.py
```

Visit `http://127.0.0.1:8000/docs` to explore the API, or
`http://127.0.0.1:8000/api/posts` to see the posts currently stored in SQLite.

## Project layout

- `main.py` — FastAPI application, API endpoints, and HTML page routes.
- `database.py` — SQLite engine, SQLAlchemy declarative base, and session
  dependency.
- `models.py` — SQLAlchemy `User` and `Post` models and their relationship.
- `schemas.py` — Pydantic request and response schemas.
- `templates/` — Jinja2 templates for the shared page layout, post listing,
  individual posts, user posts, and error pages.
- `static/` — Stylesheets, profile images, icons, and web app manifest.
- `src/buidsignals/` — Python package scaffold.
- `pyproject.toml` — project metadata and dependencies.
- `uv.lock` — locked dependency versions.

This project is under development; its API and structure may change.

## Creating posts through the API

Use `POST /api/posts` to create a post. First register a user with
`POST /api/users`, then pass that user's ID as `user_id`. The JSON request body
requires `title`, `content`, and `user_id`; the title must be 1–100 characters
and the content must be non-empty:

```json
{
  "title": "A new post",
  "content": "Post content goes here.",
  "user_id": 1
}
```

The user must exist or the request returns HTTP 404. A successful request
returns HTTP 201 with the post's generated ID and its associated author.
Invalid request bodies return HTTP 422. Posts are persisted in the local
SQLite database.

## Database and schema foundation

The application uses a local SQLite database (`blog.db`) with SQLAlchemy
`User` and `Post` models. Each post belongs to a user through `user_id`, and
the models expose the author relationship used by the API responses and HTML
templates. `database.py` provides the engine and request-scoped session
dependency; `schemas.py` defines the Pydantic request and response models.

The application calls `Base.metadata.create_all()` during startup to create
missing tables. This is a basic development setup; a schema migration workflow
is not yet provided.

## Registering users through the API

Use `POST /api/users` to register a user. The JSON request body requires a
username and a valid email address:

```json
{
  "username": "sagar",
  "email": "sagar@example.com"
}
```

A successful request returns HTTP 201 with the user's ID, username, email,
profile image information, and default profile image path. Usernames and email
addresses must be unique; a duplicate username or email returns HTTP 400.
Invalid request bodies return HTTP 422. User records are stored in the local
SQLite database. Their posts can be retrieved as JSON at
`GET /api/users/{user_id}/posts` or viewed in the browser at
`/users/{user_id}/posts`.