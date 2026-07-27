# MiniCloud Storage

A Mini Cloud Storage web app built with **Flask** and **MySQL**. Users can
register, log in, upload/download/delete files, and manage their profile.
Admins get a dashboard to oversee all users and files.

## Tech Stack
- **Backend:** Python Flask
- **Database:** MySQL
- **Auth:** Flask sessions + Werkzeug password hashing
- **Frontend:** HTML5, CSS3, vanilla JavaScript
- **File storage:** local `uploads/` folder, organized by type

---

## 1. Prerequisites
- Python 3.9+
- MySQL Server 8.x running locally (or accessible remotely)
- pip

## 2. Setup

```bash
# 1. Unzip / cd into the project
cd MiniCloudStorage

# 2. Create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment variables
cp .env.example .env
# then edit .env and set SECRET_KEY, MYSQL_USER, MYSQL_PASSWORD, MYSQL_DB
```

## 3. Create the database

Open MySQL Workbench (or the `mysql` CLI) and run the SQL files in order:

```bash
mysql -u root -p < sql/database.sql       # creates the DB + tables
mysql -u root -p < sql/procedures.sql     # optional stored procedures
```

To also load sample data, first generate real password hashes (the
placeholders in `sample_data.sql` won't let you log in):

```bash
python -c "from werkzeug.security import generate_password_hash as g; print(g('YourPassword123'))"
```

Paste the output into `sql/sample_data.sql` in place of
`REPLACE_WITH_GENERATED_HASH`, then run:

```bash
mysql -u root -p < sql/sample_data.sql
```

Or skip this entirely and just use the app's own **Sign Up** page to create
your first account — the first thing you should do afterward is manually
promote it to admin if needed:

```sql
UPDATE users SET role_id = 1 WHERE username = 'your_username';
```

## 4. Run the app

```bash
python app.py
```

Visit **http://127.0.0.1:5000** in your browser.

- Regular users land on the marketing home page, can sign up, log in, and
  reach `/dashboard`, `/files`, `/upload`, `/profile`.
- Admin accounts (role = `admin`) are redirected to `/admin/dashboard` and
  can also reach `/admin/users` and `/admin/files`.

## 5. Project Structure

```
MiniCloudStorage/
├── app.py              # entry point, blueprint registration, error handlers
├── config.py            # env-based configuration
├── database.py           # MySQL connection lifecycle (per-request)
├── routes/               # HTTP layer (auth, user, file, admin blueprints)
├── controllers/          # business logic called by routes
├── models/               # raw SQL access per table (users, files, roles)
├── utils/                # security, validators, decorators, helpers
├── templates/             # Jinja2 HTML (base + pages + admin/)
├── static/                # css/, js/, images/
├── uploads/               # documents/, images/, archives/
└── sql/                   # database.sql, sample_data.sql, procedures.sql
```

## 6. Security Notes
- Passwords are hashed with Werkzeug's `generate_password_hash`
  (PBKDF2) — never stored in plain text.
- Sessions store only `user_id`, `username`, and `role` — never the
  password hash.
- File downloads/deletes verify ownership server-side; a user can
  never access another user's files by guessing a file ID.
- Uploads are validated against an allow-list of extensions
  (`pdf, docx, png, jpg, zip`) and a 20 MB size cap, both client-side
  (for UX) and server-side (for actual enforcement).
- `secure_filename()` plus a random token prefix prevent path
  traversal and filename collisions on disk.

## 7. Deployment (brief)
- **GitHub:** push this repo, excluding `.env` and `uploads/*` (see `.gitignore`).
- **Render / PythonAnywhere:** set the same environment variables from
  `.env.example` in the platform's dashboard, point the WSGI entry at
  `app:app`, and provision a MySQL add-on or external MySQL instance.
- Always set `debug=False` and a strong random `SECRET_KEY` in production.

## 8. Testing Checklist
- [ ] Register with valid / invalid / duplicate username & email
- [ ] Login with correct / incorrect credentials
- [ ] Session persists across pages; logout clears it
- [ ] Guests are redirected away from `/dashboard`, `/upload`, `/admin/*`
- [ ] Regular users are blocked from `/admin/*` routes
- [ ] Upload valid file types under 20 MB → succeeds
- [ ] Upload disallowed type or oversized file → rejected with message
- [ ] Download only works for the file's owner (or admin)
- [ ] Delete removes both the DB row and the file on disk
- [ ] Search and type-filter return correct results
- [ ] Admin can view/delete any user (except other admins) and any file
- [ ] 404 and 500 pages render for bad routes / forced errors
- [ ] Layout adapts correctly on desktop, tablet, and mobile widths
