# Fast Cars Developer Guide

This guide explains how the Fast Cars customer frontend is structured, how it talks to the backend API, and how to extend or maintain it safely.

## Overview

Fast Cars is a Flask-based customer frontend for a car rental platform. It renders server-side templates, stores auth/session state in Flask session storage, and delegates business data to a separate backend API.

At a high level:

1. A browser request reaches a Flask blueprint route.
2. The route validates form/query inputs and calls `utils/api.py`.
3. The API layer sends HTTP requests to the backend service.
4. Responses are normalized into frontend-friendly shapes where needed.
5. The route renders a Jinja template with that data.

## Tech Stack

- Python
- Flask
- Jinja templates
- Requests
- python-dotenv
- Vanilla JavaScript
- CSS in a single shared stylesheet

Declared dependencies are in `requirements.txt`.

## Project Structure

```text
fastcars-frontend/
  app.py
  requirements.txt
  blueprints/
    auth.py
    bookings.py
    cars.py
    contact.py
    profile.py
    testimonials.py
  templates/
    base.html
    auth/
    bookings/
    cars/
    contact/
    profile/
    testimonials/
    partials/
  static/
    css/style.css
    js/main.js
  utils/
    api.py
    decorators.py
```

## Running the App Locally

### Option 1: Use an existing virtual environment

From the project root:

```powershell
venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

### Option 2: Create a new virtual environment

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

By default, the app runs with Flask’s development server and expects the backend API to be reachable separately.

## Environment Variables

`app.py` loads `.env` values using `python-dotenv`.

Supported settings:

| Variable | Purpose | Default |
| --- | --- | --- |
| `SECRET_KEY` | Flask session signing key | `fastcars-frontend-secret` |
| `API_URL` | Base URL for backend API requests | `http://fastcars-backend.onrender.com` |

Recommended `.env` example:

```env
SECRET_KEY=replace-with-a-real-secret
API_URL=http://fastcars-backend.onrender.com
```

## Application Entry Point

The app factory lives in `app.py`.

Key responsibilities:

- Load environment variables
- Configure Flask
- Register blueprints
- Add a `pretty_date` Jinja filter
- Inject shared template globals
- Redirect `/` to `/cars`

Injected globals:

- `current_year`
- `current_user`
- `today_iso`

## Blueprint Map

| Blueprint | File | Main Routes |
| --- | --- | --- |
| `auth` | `blueprints/auth.py` | `/register`, `/register/verify`, `/login`, `/forgot-password`, `/reset-password`, `/logout` |
| `cars` | `blueprints/cars.py` | `/cars`, `/cars/<car_id>` |
| `bookings` | `blueprints/bookings.py` | `/book/<car_id>`, `/my-bookings` |
| `profile` | `blueprints/profile.py` | `/profile` |
| `testimonials` | `blueprints/testimonials.py` | `/testimonials` |
| `contact` | `blueprints/contact.py` | `/contact` |

## Route Responsibilities

### Cars

`/cars`

- Fetches the full car list for brand/category options
- Fetches a filtered list for display
- Persists current filters into session
- Renders the catalog view

`/cars/<car_id>`

- Loads one car by ID
- Stores selected car ID in session
- Loads or initializes booking dates
- Builds a preview estimate from selected dates
- Renders the detail page and booking preview

### Bookings

`/book/<car_id>`

- Protected by `login_required`
- Loads selected car
- Reuses saved booking dates if available
- On `POST`, calls the backend booking endpoint
- On success, re-renders the booking page with the booking confirmation block visible

`/my-bookings`

- Protected by `login_required`
- Loads bookings and cars
- Resolves missing booking car names from known car data
- Computes simple dashboard stats

### Auth

`/register`

- Validates basic form input
- Calls `POST /api/auth/register`
- Does not persist a token
- Stores the normalized pending verification email in session
- Redirects to `/register/verify`

`/register/verify`

- Uses the pending registration email stored in session
- Calls `POST /api/auth/register/verify-otp`
- Calls `POST /api/auth/register/resend-otp` for resend behavior
- Persists the real auth token only after successful OTP verification

`/login`

- Calls `POST /api/auth/login`
- On success, persists token and user session data
- If the backend returns 403 with `Please verify your email before logging in`, redirects to the OTP page instead of treating it as a normal login failure

`/forgot-password`

- Calls `POST /api/auth/forgot-password`

`/reset-password`

- Accepts token from query string or form
- Calls `POST /api/auth/reset-password`

### Profile

`/profile`

- Protected by `login_required`
- Handles two forms using `form_type`
- `profile`: updates name and phone
- `password`: changes password
- Refreshes current user data from backend

### Testimonials

`/testimonials`

- Public `GET`: fetches visible testimonials
- Logged-in `POST`: submits a testimonial for admin review

### Contact

`/contact`

- Public page and form
- Prefills name/email/phone for logged-in users if available in session
- Sends enquiries to the backend

## Authentication and Session Model

The app uses Flask session storage rather than a frontend token store in the browser.

### Session keys currently used

| Key | Purpose |
| --- | --- |
| `token` | Bearer token for authenticated backend calls |
| `user` | Cached current user object for templates and route helpers |
| `filters` | Last-used car listing filters |
| `selected_car_id` | Last viewed car detail page |
| `selected_booking_car_id` | Car currently used in booking flow |
| `booking_dates` | Saved booking date selection |
| `pending_verification_email` | Email awaiting OTP verification |
| `pending_verification_expires_in_minutes` | OTP expiry metadata for UI |
| `pending_verification_next` | Post-verification redirect target |

### Login protection

Protected routes use `utils/decorators.py`.

If no token exists in session:

- The user is flashed an error
- They are redirected to login
- `next=request.path` is attached so the route can continue later

Important caveat:

- `request.path` preserves the path but not query parameters. If you need query-string round-tripping on protected routes, this decorator would need to be updated.

## API Integration Layer

All backend calls go through `utils/api.py`.

### What `utils/api.py` does

- Resolves the backend base URL
- Attaches bearer auth headers from session when needed
- Normalizes some backend payloads
- Wraps network and HTTP errors in `ApiError`
- Provides compatibility fallbacks for some endpoints

### Error model

`ApiError` now carries:

- `message`
- `status_code`
- `payload`

This allows routes to handle special cases such as the login 403 unverified-email flow.

### Important helpers

| Function | Purpose |
| --- | --- |
| `fetch_cars()` | Load car list with optional filters |
| `fetch_car()` | Load one car |
| `register_user()` | Start signup via `/api/auth/register` |
| `verify_registration_otp()` | Finish signup via `/api/auth/register/verify-otp` |
| `resend_registration_otp()` | Resend OTP via `/api/auth/register/resend-otp` |
| `login_user()` | Authenticate via `/api/auth/login` |
| `persist_login()` | Save token then fetch current user |
| `forgot_password()` | Request reset link |
| `reset_password()` | Complete password reset |
| `fetch_me()` | Load current user with fallback endpoint support |
| `update_profile()` | Update user profile |
| `change_password()` | Change password |
| `create_booking()` | Submit booking request |
| `fetch_my_bookings()` | Load booking history |
| `fetch_testimonials()` | Load visible testimonials |
| `submit_testimonial()` | Submit testimonial for moderation |
| `submit_enquiry()` | Send contact enquiry |
| `subscribe_to_newsletter()` | Prefer new newsletter endpoint, fallback to old one |

### Endpoint fallback behavior

`_request_first_success()` supports compatibility across backend versions:

- `fetch_me()` tries `/api/users/me` then `/api/auth/me`
- `subscribe_to_newsletter()` tries `/api/newsletter/subscribe` then `/api/subscribe`

### Current timeout behavior

All requests currently use:

- `timeout=8`

If the backend is slow or remote, this may need tuning.

## Backend Endpoints Consumed

The frontend currently relies on these backend routes:

| Frontend Use | Backend Endpoint |
| --- | --- |
| Register step 1 | `POST /api/auth/register` |
| Verify OTP | `POST /api/auth/register/verify-otp` |
| Resend OTP | `POST /api/auth/register/resend-otp` |
| Login | `POST /api/auth/login` |
| Forgot password | `POST /api/auth/forgot-password` |
| Reset password | `POST /api/auth/reset-password` |
| Current user | `GET /api/users/me` or `GET /api/auth/me` |
| Update profile | `PATCH /api/users/me` |
| Change password | `PATCH /api/users/me/password` |
| List cars | `GET /api/cars/` |
| One car | `GET /api/cars/<id>` |
| Create booking | `POST /api/bookings/` |
| My bookings | `GET /api/bookings/me` |
| Testimonials list | `GET /api/testimonials/` |
| Testimonial submit | `POST /api/testimonials/` |
| Contact enquiry | `POST /api/enquiries` |
| Newsletter helper | `POST /api/newsletter/subscribe` or `POST /api/subscribe` |

## Data Normalization

The frontend normalizes backend payloads for consistency.

### Cars

`_normalize_car()` ensures:

- A stable `id`
- Friendly brand labels
- Cleaned car names
- Safe defaults for missing fields
- A fallback image URL

### Users

`_normalize_user()` standardizes:

- `id`
- `name`
- `email`
- `phone`
- `role`
- `avatar_url`

### Bookings

`_normalize_booking()` standardizes:

- Booking reference
- Car name/id
- Dates
- Status
- Total cost/price aliases

### Testimonials

`_normalize_testimonial()` standardizes:

- User-facing name
- Rating
- Visibility flag
- Created timestamp

## Template Architecture

All pages extend `templates/base.html`.

### Shared layout features

- Sticky header
- Mobile nav toggle
- Shared flash message region
- Footer links
- Shared stylesheet and script

### Reusable template macros

`templates/partials/macros.html` provides:

- `metric_card`
- `tag`
- `status_badge`
- `empty_state`
- `car_card`

These macros are the first place to look if you want to keep card and status UI consistent.

## Frontend JavaScript

`static/js/main.js` handles a small set of progressive enhancement behaviors:

- Mobile nav toggle
- Auto-dismiss flash messages
- Booking date calculator on detail and booking pages

### Booking calculator behavior

When a container has:

- `data-booking-calculator`

the script:

- Watches start/end date inputs
- Prevents end date from being earlier than start date
- Recomputes duration and total
- Updates the booking CTA URL on detail pages

## Styling

Shared styling lives in `static/css/style.css`.

Current style characteristics:

- Single CSS file for the whole app
- CSS custom properties at `:root`
- Grid/flex layout system
- Responsive collapse points around tablet/mobile sizes
- Auth-specific responsive refinements

If you are changing layout primitives, test at least:

- Desktop
- Tablet-width breakpoint
- Mobile-width breakpoint
- Auth forms
- Booking pages

## OTP Signup Flow Details

This is one of the most important current behaviors in the app.

### Register flow

1. User submits `/register`
2. Frontend calls `register_user()`
3. Backend responds with verification metadata
4. Frontend stores pending verification email in session
5. User is redirected to `/register/verify`

### Verify flow

1. User enters OTP
2. Frontend calls `verify_registration_otp()`
3. Backend returns token payload
4. Frontend calls `persist_login()`
5. Frontend redirects to saved target or `/cars`

### Resend flow

1. User clicks `Resend code`
2. Frontend calls `resend_registration_otp()`
3. Frontend refreshes pending verification metadata in session

### Login 403 recovery

If `login_user()` raises `ApiError` with:

- `status_code == 403`
- message `Please verify your email before logging in`

the frontend stores the login email as pending verification state and redirects to `/register/verify`.

## Common Extension Tasks

### Add a new page

1. Create or update a blueprint route
2. Add template under `templates/`
3. Add nav link in `base.html` if needed
4. Add API helper in `utils/api.py` if the page needs backend data
5. Reuse macros where possible

### Add a new backend API call

1. Create a helper in `utils/api.py`
2. Normalize response data if the backend shape is inconsistent
3. Raise backend errors through `ApiError`
4. Keep route logic in the blueprint thin
5. Render user-friendly flash messages in the route

### Add a new protected route

1. Decorate it with `@login_required`
2. Make sure it degrades well if session is stale
3. Decide whether `next` handling should preserve query params

### Add a new form

Recommended pattern:

1. Validate cheap client-side attributes in the template
2. Validate again in the route
3. Call the API helper
4. Catch `ApiError`
5. Flash success/error feedback
6. Redirect or re-render intentionally

## Known Limitations and Maintenance Notes

- The frontend depends heavily on backend availability; there is no offline fallback.
- There is no automated test suite in this repository today.
- The newsletter helper exists in the API layer, but no active newsletter form was found in the Flask UI.
- `plotly` is declared in `requirements.txt`, but no current server-rendered page in this frontend visibly depends on it.
- Session state is convenient but means browser session loss clears pending OTP and some in-progress UI context.
- `persist_login()` performs an extra backend call to fetch the current user after receiving a token.

## Suggested Smoke Tests After Changes

Run syntax checks:

```powershell
python -m py_compile app.py blueprints\auth.py blueprints\bookings.py blueprints\cars.py blueprints\contact.py blueprints\profile.py blueprints\testimonials.py utils\api.py
```

Then manually verify:

1. Browse cars and apply filters
2. Open a detail page and change booking dates
3. Register, verify OTP, and confirm login state
4. Trigger login with an unverified email and confirm OTP redirect
5. Submit a booking request
6. Open My Bookings
7. Update profile and password
8. Submit a contact enquiry
9. Submit a testimonial while logged in

## Debugging Tips

If the UI loads but data is missing:

- Check `API_URL`
- Confirm the backend is running
- Check flash messages in the page
- Inspect backend response shape against normalization helpers

If login succeeds but the UI still behaves like a guest:

- Confirm `persist_login()` completed successfully
- Confirm `fetch_me()` returns a user
- Check whether session storage is being cleared unexpectedly

If OTP verification loops back to register:

- Check whether `pending_verification_email` is present in session
- Confirm the backend returns the expected verify/resend payloads

## Documentation Pairing

For end-user behavior and page walkthroughs, see `USER_GUIDE.md`.
