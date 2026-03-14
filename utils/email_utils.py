import smtplib
import ssl
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText


def send_email(to_email, subject, html_body, cfg):
    """Send HTML email via SMTP. Silently skips if credentials not configured."""
    if not cfg.get('MAIL_USERNAME') or not cfg.get('MAIL_PASSWORD'):
        return False
    try:
        msg = MIMEMultipart('alternative')
        msg['Subject'] = subject
        msg['From']    = cfg['MAIL_USERNAME']
        msg['To']      = to_email
        msg.attach(MIMEText(html_body, 'html'))

        context = ssl.create_default_context()
        with smtplib.SMTP(cfg['MAIL_SERVER'], cfg['MAIL_PORT']) as server:
            server.ehlo()
            server.starttls(context=context)
            server.login(cfg['MAIL_USERNAME'], cfg['MAIL_PASSWORD'])
            server.sendmail(cfg['MAIL_USERNAME'], to_email, msg.as_string())
        return True
    except Exception as e:
        print(f"[Mail] Failed: {e}")
        return False


def registration_email_html(user_name, event):
    return f"""<!DOCTYPE html>
<html><head><style>
body{{font-family:'Segoe UI',sans-serif;background:#0d0d1a;margin:0;padding:30px;}}
.wrap{{max-width:560px;margin:auto;background:#1a1a35;border-radius:16px;overflow:hidden;}}
.hdr{{background:linear-gradient(135deg,#1a1a2e,#0f3460);padding:36px;text-align:center;}}
.hdr h1{{color:#e94560;margin:0;font-size:26px;letter-spacing:3px;}}
.hdr p{{color:#9ba3c0;margin:6px 0 0;font-size:13px;}}
.body{{padding:32px;}}
.body p{{color:#c8cce8;font-size:15px;line-height:1.7;}}
.card{{background:#12122a;border-left:4px solid #e94560;border-radius:8px;padding:20px;margin:20px 0;}}
.card h2{{color:#eef0f8;margin:0 0 14px;font-size:18px;}}
.row{{display:flex;gap:10px;margin:8px 0;color:#9ba3c0;font-size:14px;}}
.badge{{display:inline-block;background:#e94560;color:white;padding:4px 14px;border-radius:20px;font-size:12px;font-weight:700;margin-top:10px;}}
.foot{{background:#12122a;padding:18px 32px;text-align:center;color:#5c6480;font-size:12px;}}
</style></head><body>
<div class="wrap">
  <div class="hdr"><h1>EVENTPRO</h1><p>College Event Management System</p></div>
  <div class="body">
    <p>Dear <strong style="color:#eef0f8">{user_name}</strong>,</p>
    <p>Your registration has been <strong style="color:#34d399">confirmed</strong>! Here are your details:</p>
    <div class="card">
      <h2>{event['title']}</h2>
      <div class="row">📅 {event['event_date']}</div>
      <div class="row">📍 {event['venue']}</div>
      <div class="row">🏷️ {event['category'] or 'General'}</div>
      {'<div class="row">💳 Amount Paid: ₹' + str(int(event['price'])) + '</div>' if event['is_paid'] else '<span class="badge">FREE EVENT</span>'}
    </div>
    <p>Please carry your college ID and this email on event day.</p>
  </div>
  <div class="foot">© 2024 EventPro — This is an automated message.</div>
</div></body></html>"""
