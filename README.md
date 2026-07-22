# Heartwood & Co. — Carpenter Portfolio Website

A Flask website showcasing a carpenter's work (doors, windows, interiors,
and more), where customers can browse by section, like and comment on
photos, and send an enquiry straight to the carpenter's WhatsApp.

## What's included

- **Customer side**: register, log in, a dashboard with sections (Door
  Design, Window Design, Interior Design, Others — plus any you add),
  photo galleries, like/comment on each work, and a "Send to WhatsApp"
  button that opens a pre-filled WhatsApp chat with the carpenter.
- **Carpenter (admin) side**: a single admin account, a dashboard showing
  total likes/comments/enquiries and a per-work breakdown, and full CRUD
  (add/edit/delete) for both works and sections.
- WhatsApp sending uses `wa.me` links — no paid API needed, since this is
  the customer opening a chat with the carpenter (not an automated
  message being sent on your behalf).

## 1. Install

```bash
python -m venv venv
```
Activate it:
- Windows: `venv\Scripts\activate`
- Mac/Linux: `source venv/bin/activate`

Then:
```bash
pip install -r requirements.txt
```

## 2. Run it

```bash
python app.py
```

Open **http://127.0.0.1:5000** in your browser. The database
(`carpenter_site.db`) and the default sections (Door Design, Window
Design, Interior Design, Others) are created automatically the first
time you run it.

## 3. Create the carpenter (admin) account

Since only one carpenter account is allowed, there's no public admin
registration page. The first time you visit:

**http://127.0.0.1:5000/admin/login**

it will automatically send you to a one-time setup page
(`/admin/setup`) to create that single account — username, password,
business name, and your WhatsApp number (digits only, with country
code, e.g. `919876543210` for India, `14155551234` for the US — no `+`
or spaces). Once created, that setup page locks itself and always
redirects to the normal login from then on.

## 4. Add your work

Log in at `/admin/login`, go to **Works → + Add work**, and fill in:
- Title, description
- Section (Door Design / Window Design / Interior Design / Others, or
  any custom section you add under **Sections**)
- Material and dimensions (optional — shown as small tags on the photo)
- The photo itself

## 5. How customers reach you on WhatsApp

Every work page has a **Send to WhatsApp** button. When a customer taps
it, the app:
1. Logs the enquiry (so you can see it on your admin dashboard), then
2. Opens `https://wa.me/<your number>?text=<their message>` — which
   opens WhatsApp (app or web) with a chat to you, message pre-filled.

They still have to hit "send" on their end — that's a WhatsApp platform
requirement, not something any app can skip. There's no bot involved;
it's just a shortcut into a normal WhatsApp conversation.

**The photo is included automatically.** WhatsApp's `wa.me` links can
only pre-fill text, not attach an image file directly, so the app appends
a direct link to the work's current photo at the end of the message.
When the customer taps send, WhatsApp shows that link with a preview,
so you can immediately see which piece they mean.

**"✨ Suggest a message" button.** Next to the message box, customers can
tap a button to get a ready-to-send enquiry message written for that
specific work (using its title, category, material, and dimensions) —
they can send it as-is or edit it first.
- Out of the box this uses a built-in template, so it works with no
  setup.
- If you set an `ANTHROPIC_API_KEY` environment variable and install the
  `anthropic` package (`pip install anthropic`, also listed commented-out
  in `requirements.txt`), the button instead calls Claude to write a
  more natural, one-off message for each work.

## 6. Deploying it live (so it's not just on your computer)

This uses SQLite and local file storage, which is perfect for
development and small-scale use, but for a public production website
you'd want to:
- Host it on a platform like Render, Railway, PythonAnywhere, or a small
  VPS.
- Set `SECRET_KEY` as a real environment variable (see `config.py`) instead of the default dev value.
- Consider swapping SQLite for PostgreSQL if you expect heavy traffic
  (SQLite is fine for a single small business site).
- Serve uploaded photos via a proper static file host or CDN if the
  photo library grows large.

None of that is required to use the site locally or on a small VPS —
it's only worth doing once you're getting real traffic.

## Project structure

```
carpenter_site/
├── app.py                  # App factory, seeds default sections
├── config.py                # App configuration
├── extensions.py            # Flask-SQLAlchemy + Flask-Login setup
├── models.py                 # Customer, Carpenter, Category, Work, Like, Comment, Enquiry
├── customer_routes.py        # Register/login, dashboard, gallery, like/comment/enquire
├── carpenter_routes.py       # Admin setup/login, dashboard, full CRUD
├── requirements.txt
├── static/
│   ├── css/style.css         # Design system (warm wood palette, Fraunces + Inter + JetBrains Mono)
│   └── uploads/               # Uploaded work photos land here
└── templates/
    ├── base.html
    ├── customer/               # landing, register, login, dashboard, category, work_detail
    └── carpenter/               # setup, login, dashboard, works_list, work_form, categories, settings
```

## Tested

The full flow was tested end-to-end (admin setup → add work → customer
register → browse → like → comment → WhatsApp enquiry redirect → admin
sees updated stats → edit/delete work → add section → update settings)
using Flask's test client before delivering this to you, so the core
flows are confirmed working.
