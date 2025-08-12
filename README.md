# Beatport Promo Watch

A scheduled bot that scans Beatport/Beatportal pages for discount or promotion language and alerts you via email and SMS.

## How it works
- Runs on a schedule via GitHub Actions (or locally).
- Fetches a small set of public URLs.
- Regex scans for promo keywords (e.g., `% off`, `discount`, `sale`, `promo code`, `coupon`, `Black Friday`, `Cyber Weekend`).
- Caches seen snippets to avoid duplicate alerts.
- Sends email (Gmail SMTP by default) and SMS (Twilio).

## Quick Start

1. **Create a new GitHub repo** and upload this project.
2. **Add GitHub Secrets** (Settings → Secrets and variables → Actions):

   Required:
   - `GMAIL_USER` – your Gmail address (sender)
   - `GMAIL_APP_PASSWORD` – App Password from Google Account → Security → App passwords
   - `EMAIL_TO` – destination email (e.g., peterkim1@gmail.com)
   - `TWILIO_ACCOUNT_SID` – from Twilio console
   - `TWILIO_AUTH_TOKEN` – from Twilio console
   - `TWILIO_FROM` – your Twilio number (E.164, e.g., +1415xxxxxxx)
   - `SMS_TO` – destination number (E.164, e.g., +15107616059)

3. **(Optional) Edit** `urls_seed.txt` to add more pages to watch.
4. **Run it**: 
   - Locally: `python beatport_watch.py` after exporting the above env vars.
   - In GitHub: use the `Run workflow` button or wait for the schedule.

## Tuning

- Adjust `KEYWORDS` in `beatport_watch.py` to be stricter/looser.
- Add denylist logic if you get false positives.
- Increase frequency in November (Black Friday/Cyber Week) by editing cron or creating a second workflow with a tighter schedule.
- Be polite: keep URL list focused and avoid aggressive schedules.

## Notes

- Uses only public pages. Respect robots/ToS and avoid heavy scraping.
- If you prefer **SendGrid** for email, replace the `send_email` function with their API and store `SENDGRID_API_KEY` as a secret.

