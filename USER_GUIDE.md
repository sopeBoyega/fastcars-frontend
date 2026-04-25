# Fast Cars User Guide

This guide explains how to use the Fast Cars customer web app from first visit through booking, account management, and support.

## What This App Does

Fast Cars is a customer-facing car rental frontend. It lets you:

- Browse available cars
- Filter cars by brand and category
- View car details and estimated rental totals
- Create an account and verify your email with a one-time code
- Log in and manage your profile
- Submit booking requests
- Review your booking history
- Read and submit testimonials
- Contact support before or after booking

The app is designed so guests can browse inventory freely, while account-only actions such as booking, profile management, and testimonial submission require login.

## Main Navigation

You can use the top navigation bar to move between the main areas:

- `Cars`: browse available vehicles
- `Bookings`: view your reservation history after login
- `Testimonials`: read approved customer feedback
- `Contact`: send an enquiry to the team
- `Login` / `Create account`: sign in or register
- `Profile`: visible after login
- `Logout`: visible after login

The site also includes:

- A sticky header so navigation stays visible
- Flash messages at the top of the page for success, info, and error feedback
- Mobile navigation via the menu button on smaller screens

## Starting as a Guest

You do not need an account to:

- Browse the car inventory
- Filter available cars
- Open a car detail page
- Estimate rental duration and cost
- Read testimonials
- Send a contact enquiry

You do need an account to:

- Continue into the booking request form
- View your own bookings
- Update your profile
- Change your password from the profile page
- Submit a testimonial

## Newsletter Signup

The cars page includes a newsletter section for guests and logged-in customers.

Submit an email address to receive Fast Cars updates. If you are logged in, the form starts with your account email.

## Creating an Account

Open the `Create account` page and complete:

- Full name
- Email address
- Phone number
- Password
- Confirm password

### What happens next

Registration is a two-step flow:

1. You submit the registration form.
2. Fast Cars sends a one-time verification code to your email.
3. You are moved to the OTP verification screen.
4. You enter the code to finish account creation.
5. After successful verification, you are signed in automatically.

### Important notes

- Registration does not immediately log you in anymore.
- Your email address is normalized before the verification step.
- If the email is already in use, the app shows the backend error message.

## Verifying Your Email with OTP

After registration, the app opens the email verification page.

On this page you can:

- See the email address the code was sent to
- Enter the one-time password
- Resend the code
- Go back to login
- Start over with a different email address

### When to use “Resend code”

Use `Resend code` if:

- The original code did not arrive
- The code expired
- You entered the wrong code too many times and need a fresh one

### Common OTP-related messages

You may see backend-driven messages such as:

- `Invalid OTP`
- `OTP has expired. Request a new code.`
- `Too many invalid attempts. Request a new code.`
- `No pending registration found for this email`

If that happens:

- Double-check the email shown on the page
- Use the newest code in your inbox
- Click `Resend code` if needed

## Logging In

Use the login page to enter:

- Email address
- Password

### Unverified email behavior

If you try to log in before verifying your email and the backend returns:

- `Please verify your email before logging in`

the app will send you to the OTP verification screen instead of treating it like a bad password.

## Forgot Password and Reset Password

If you forget your password:

1. Open `Forgot your password?`
2. Enter the email linked to your account
3. Submit the form
4. Check your email for the reset link
5. Open the reset link
6. Enter and confirm a new password

### Password reset rules

- New password must be at least 8 characters
- Confirmation must match the new password
- The reset page requires a valid token from the email link

If you open the reset page without a valid token, the app will ask you to request a fresh reset link.

## Browsing Cars

The `Cars` page is the main landing page of the application.

Here you can:

- View currently available inventory
- See how many cars, brands, and categories are available
- Filter by brand
- Filter by category
- Reset filters
- Open a full detail page for any car

### Filter tips

- Start with `All brands` and `All categories` if you are unsure
- Narrow by category first if the trip type matters more than the make
- Narrow by brand first if you already know what manufacturer you prefer

If no cars match your filters, the app shows an empty state with options to reset filters or contact support.

## Viewing Car Details

Each car detail page shows:

- Car name and category
- Description
- Fuel type
- Transmission
- Number of seats
- Daily rental rate
- Main image and optional preview images

The detail page also includes a booking preview form where you can:

- Pick a start date
- Pick an end date
- Refresh the estimate
- See live duration and estimated total

### Booking preview behavior

- The app prevents an end date earlier than the start date
- The estimate updates from the selected dates
- Your selected dates are kept in session so later steps can reuse them

If you are not logged in, the main action becomes `Log in to continue`.

If you are logged in, the main action becomes `Continue to booking`.

## Submitting a Booking Request

After login, you can continue from the car detail page into the booking page.

The booking page shows:

- The selected car
- Your chosen dates
- Estimated number of days
- Daily rate
- Estimated total

### To submit a booking

1. Review the car and dates
2. Adjust pickup and return dates if needed
3. Click `Submit booking request`

### After submission

If successful, the page shows a confirmation panel with:

- Booking reference
- Booking status
- Confirmed date range
- Total cost

You can then open `View my bookings`.

## Viewing My Bookings

The `My Bookings` page is available after login.

It summarizes:

- Total bookings
- Pending bookings
- Confirmed bookings
- Lifetime booking value

The bookings table shows:

- Reference
- Car
- Start date
- End date
- Days
- Total
- Status
- Created date

### Status meanings

The exact status values come from the backend. Common examples include:

- `Pending`: request submitted but not yet approved
- `Confirmed`: approved reservation
- Other statuses may appear if the backend introduces them later

## Managing Your Profile

The `Profile` page is a protected page for signed-in users.

You can:

- Update your name
- Update your phone number
- View your email address
- Change your password

### Profile notes

- Email is displayed but not editable from this page
- Password updates are handled in a separate form on the same page
- Profile changes update your stored session user details

### Password change tips

- Complete all password fields
- Make sure the new password and confirmation match
- If the backend rejects the password change, the page will show the backend message

## Reading and Submitting Testimonials

The `Testimonials` page shows approved customer feedback.

Guests can:

- Read published testimonials

Signed-in users can also:

- Submit a testimonial message for admin review

### Important note

Testimonial submissions are moderated. That means:

- Your testimonial is not published instantly
- It only becomes visible after admin review and activation

## Contacting Support

The `Contact` page is open to both guests and logged-in users.

Use it for:

- Availability questions
- Pickup or logistics questions
- Business rental requests
- General trip planning support

The form includes:

- Name
- Email
- Phone
- Message

If you are logged in, some fields may already be pre-filled from your account.

## Helpful System Behaviors

### Flash messages

The app displays temporary notifications for:

- Success
- Info
- Errors

These messages appear near the top of the page and disappear automatically after a short time.

### Saved progress between pages

The app stores some temporary information in session to reduce repeated input, including:

- Selected booking dates
- Pending email verification email address
- Logged-in user details

### Mobile behavior

On smaller screens:

- Navigation collapses behind a toggle button
- Large grids stack into single-column layouts
- Auth and booking pages become more vertical for easier reading

## Troubleshooting

### I registered but I am not logged in

That is expected. Registration now requires email verification first. Complete the OTP step to finish account creation and receive the real login token.

### I cannot log in and I know my password is correct

If your email is not yet verified, the app will redirect you to the OTP verification page. Check your email for the verification code or use `Resend code`.

### I cannot see my booking

Check `My Bookings`. If it is not there:

- Make sure you submitted the booking while signed in
- Refresh the page
- Confirm the backend accepted the request
- Contact support if the issue continues

### I opened reset password and it says a token is required

Go back to `Forgot Password` and request a fresh email reset link. Then open the secure link from your email.

### No cars are showing

Possible causes:

- The backend returned no active cars
- Your filters are too narrow
- The backend service is temporarily unavailable

Try resetting filters first. If the issue remains, contact support.

## Best Practices for Users

- Verify your email as soon as you register
- Review date selections carefully before submitting a booking
- Keep your phone number updated in your profile
- Use the contact page when availability or logistics are unclear
- Check `My Bookings` for the latest booking status instead of relying only on memory or email

## Quick Page Summary

| Page | Purpose | Login Required |
| --- | --- | --- |
| `/cars` | Browse and filter available cars | No |
| `/cars/<car_id>` | View car details and estimate a trip | No |
| `/register` | Start account creation | No |
| `/register/verify` | Verify email with OTP | No |
| `/login` | Sign in | No |
| `/forgot-password` | Request reset email | No |
| `/reset-password` | Set a new password from reset link | No |
| `/book/<car_id>` | Submit a booking request | Yes |
| `/my-bookings` | View booking history and stats | Yes |
| `/profile` | Manage profile and password | Yes |
| `/testimonials` | Read or submit testimonials | Read: No, Submit: Yes |
| `/contact` | Send an enquiry | No |

## Need Help?

If something is unclear or a booking/account step fails:

- Use the `Contact` page
- Include your email address and a short description of the issue
- Mention any exact error message you saw on screen
