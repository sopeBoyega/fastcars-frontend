# FastCars User Guide

## Welcome

FastCars is a Streamlit-based car booking application that helps users browse available vehicles, review car details, submit booking requests, manage account information, contact support, and share testimonials. This guide is written for first-time users and explains how to move through the app with confidence.

## What You Can Do in FastCars

- Explore a curated inventory of cars by brand and category.
- Open a full vehicle detail page before making a booking decision.
- Create an account and sign in to unlock protected features.
- Submit booking requests with pickup and return dates.
- View booking history and current reservation statuses.
- Update profile details and change account passwords.
- Contact the support team with trip or availability questions.
- Read public testimonials and submit your own feedback.

## Before You Start

You can browse parts of the app without signing in, but booking, profile management, and booking history require an authenticated account.

If the live backend is unavailable, the app may switch to sample data automatically. When that happens, you will still be able to explore the interface, test the flow, and see how the product works.

### Demo Access

If the backend is offline, the application supports a demo login:

- Email: `demo@fastcars.test`
- Password: `demo1234`

## Getting Started

### 1. Launch the App

When FastCars opens, you land on the main overview page. This page introduces the app, highlights key actions, and provides direct links to major areas such as browsing cars, managing bookings, and updating your profile.

### 2. Use the Sidebar

The left sidebar is the main navigation area. It gives you access to:

- `Overview`
- `Browse Cars`
- `Car Detail`
- `Book Car`
- `My Bookings`
- `Profile`
- `Testimonials`
- `Contact`
- `Register`
- `Login`
- `Forgot Password`

If you are logged in, the sidebar also shows your signed-in status and a `Log out` button.

## Onboarding

### Create an Account

To register:

1. Open the `Register` page from the sidebar.
2. Enter your full name.
3. Enter your email address.
4. Enter your phone number.
5. Create and confirm your password.
6. Select `Create account`.

Important notes:

- Name, email, and password are required.
- Your password and confirmation must match.
- After successful registration, the app signs you in automatically.

### Sign In

To log in:

1. Open the `Login` page.
2. Enter your email address.
3. Enter your password.
4. Select `Log in`.

After signing in successfully, you can move straight to the car listings and use protected features.

### Recover Your Password

If you cannot access your account:

1. Open `Forgot Password`.
2. Enter the email address linked to your account.
3. Select `Send reset link`.
4. If you already have a reset token, continue to `Reset Password`.
5. Enter your reset token and new password.
6. Confirm the new password and submit.

## Navigation Guide

### Overview Page

The overview page is the app's home screen. It is designed to help you decide where to go next.

Main items on this page:

- Intro section describing the product.
- KPI cards showing booking flow, search style, and available customer tools.
- Feature panels explaining browsing, booking, and account management.
- Newsletter form for updates and offers.
- Quick links to browsing, bookings, and profile pages.

### Browse Cars

This is the main discovery page for the vehicle catalog.

What you can do:

- Filter cars by `Brand`.
- Filter cars by `Category`.
- Compare visible cars in a multi-column card layout.
- Open a car's detail page by selecting `View details`.

What appears on each car card:

- Vehicle image
- Category
- Car name
- Short description
- Core specs such as seats, transmission, and fuel type
- Daily rental rate

Tips:

- Start broad with category if you are not sure what you want.
- Narrow by brand when you already know your preferred manufacturer.
- Your filters stay saved during the session, so you can move around without losing your shortlist.

### Car Detail

The car detail page gives you a closer look at a selected vehicle.

What you will see:

- A larger car image
- Vehicle description
- Daily rate
- Fuel type
- Availability status
- Booking preview area with date pickers

What you can do here:

- Review the selected car in more detail.
- Choose pickup and return dates.
- See an estimated trip duration and total cost before continuing.
- Move to the booking page if you are logged in.

If you are not logged in, the app prompts you to sign in before continuing to booking.

### Book Car

The booking page is where you confirm the reservation request.

What happens on this page:

- The selected vehicle is shown again for confirmation.
- Your pickup and return dates can be adjusted.
- The app recalculates the number of days and estimated total.
- You can submit the booking request using `Submit booking request`.

After submission:

- A confirmation message appears.
- A booking summary panel may display the booking reference, dates, status, and total.
- You can open `My Bookings` to track the request.

### My Bookings

This page is available only to signed-in users.

What you will find:

- Total number of bookings
- Count of pending bookings
- Count of confirmed bookings
- Lifetime booked value
- A booking history table

The booking table can include:

- Reference
- Car
- Start Date
- End Date
- Days
- Total
- Status
- Created date

If you have not made any bookings yet, the page gives you a quick link back to browsing.

### Profile

This page is available only to signed-in users and is split into two main areas.

#### Personal Details

You can:

- View your name, email, and role
- Edit your full name
- Edit your phone number
- Save your changes

Current limitation:

- Email editing is disabled.
- Avatar upload is not currently supported.

#### Change Password

You can:

- Enter your current password
- Enter a new password
- Confirm the new password
- Update your password

The app validates that the new passwords match before submission.

### Testimonials

This page serves two purposes:

- It displays public customer reviews.
- It allows logged-in users to submit their own testimonial.

How submissions work:

- Signed-in users can enter a testimonial message and submit it.
- New testimonials are treated as moderated content and may appear only after review or activation.

### Contact

Use the `Contact` page when you have pre-booking or support questions.

Typical reasons to use it:

- Ask about vehicle availability
- Clarify pickup expectations
- Enquire about long rentals
- Request help for business or special-use trips

The form collects:

- Name
- Email
- Phone
- Message

If you are signed in, the form may already be prefilled with your saved information.

## Core Features Explained

### Smart Vehicle Browsing

The app focuses on quick comparison. Instead of overwhelming you with long descriptions upfront, it shows the essentials first and lets you drill down only when needed.

### Session-Based Progress

FastCars remembers selected items during the current session. For example:

- Selected browse filters remain available while navigating.
- A chosen car is carried from the browse page to the detail page.
- Booking dates can be reused between the detail page and the booking page.

This reduces repetition and makes the flow feel continuous.

### Booking Estimation

Before you commit to a reservation request, the app estimates:

- Total booking duration in days
- Approximate booking cost

This estimate updates when the selected dates change.

### Protected Account Areas

Some features are intentionally protected and require login:

- Booking submission
- Booking history
- Profile viewing and editing

If you try to access these areas while signed out, the app will prompt you to log in first.

## Advanced Usage

### Compare Cars Efficiently

For a faster decision-making flow:

1. Open `Browse Cars`.
2. Set category first.
3. Reduce the list further with brand.
4. Open one or two strong options in `Car Detail`.
5. Use the booking estimate to compare likely total spend.

### Use the App During Backend Downtime

If the backend service is not reachable, FastCars may automatically show sample data. In that mode:

- You can still browse cars.
- You can still test the booking flow.
- Booking history and testimonials may show sample content.
- Success messages may still appear even though live server persistence is unavailable.

This mode is especially helpful for demos, UI reviews, and onboarding walkthroughs.

### Resume a Booking Flow

Because the app stores selected car ids and booking dates in session state, you can often:

- View a car
- Switch pages
- Return to the booking flow without re-entering everything

This is most useful when comparing options before sending the final reservation request.

### Submit Better Support Requests

For the fastest help on the `Contact` page, include:

- Your intended pickup and return dates
- The car or category you are interested in
- Any special trip requirements
- A phone number where you can be reached quickly

## Best Practices for First-Time Users

- Register before booking so your reservation can be tied to your account cleanly.
- Review the estimated total on the car detail or booking page before submitting.
- Check `My Bookings` after submitting a request to monitor status updates.
- Keep your phone number current in the `Profile` page so support can reach you easily.
- Use the testimonials page to understand how previous customers experienced the service.

## Troubleshooting

### I cannot book a car

Possible reasons:

- You are not logged in.
- No car has been selected yet.
- The app is using fallback data and the live backend is unavailable.

What to do:

- Sign in first.
- Start again from `Browse Cars` or `Car Detail`.
- Re-enter your dates and try again.

### I opened the booking page and no car is loaded

This usually means you navigated to the booking page directly without selecting a vehicle first.

Fix:

1. Go to `Browse Cars`.
2. Select `View details` on a vehicle.
3. Continue from the detail page into booking.

### My booking history is empty

Possible explanations:

- You have not submitted a booking yet.
- You are logged into a different account.
- The backend is unavailable and sample mode is active.

### I cannot access my profile or bookings

Those areas require authentication. Sign in from the `Login` page, then try again.

### I changed my password but want to verify it

Return to the `Login` page after updating your password and sign in with the new credentials.

## Quick Start Summary

If you want the fastest path through the app:

1. Register or log in.
2. Open `Browse Cars`.
3. Filter by brand or category.
4. Open a car detail page.
5. Choose dates and review the estimate.
6. Continue to `Book Car`.
7. Submit your booking request.
8. Track the result in `My Bookings`.

## Final Notes

FastCars is designed to keep the booking journey simple, visually clear, and low-friction. Even when some live services are unavailable, the app still supports exploration and walkthroughs through its fallback sample mode. For the best experience, sign in before making bookings and use the sidebar as your primary navigation anchor throughout the app.
