# Gmail SMTP Setup for Django CarPool Project

This guide will help you set up Gmail SMTP for sending OTP emails in your Django carpooling project.

## Prerequisites
- A Gmail account
- Django project with email functionality

## Step 1: Enable 2-Factor Authentication

1. Go to your [Google Account settings](https://myaccount.google.com/)
2. Click on "Security" in the left sidebar
3. Under "Signing in to Google", click on "2-Step Verification"
4. Follow the prompts to enable 2FA if not already enabled

## Step 2: Generate App Password

1. After enabling 2FA, go back to the "Security" section
2. Under "Signing in to Google", click on "App passwords"
3. Select "Mail" as the app and "Other (Custom name)" as the device
4. Enter "Django CarPool" as the custom name
5. Click "Generate"
6. **Copy the 16-character app password** (you won't be able to see it again)

## Step 3: Update Django Settings

Open your `carpooling_project/settings.py` file and update the email configuration:

```python
# Email Configuration for Gmail SMTP
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = 'your-email@gmail.com'  # Replace with your Gmail address
EMAIL_HOST_PASSWORD = 'your-16-char-app-password'  # Replace with generated app password
DEFAULT_FROM_EMAIL = 'CarPool <your-email@gmail.com>'

# Optional: For debugging email issues
EMAIL_USE_SSL = False  # Use TLS instead
EMAIL_TIMEOUT = 60
```

## Step 4: Environment Variables (Recommended)

For security, use environment variables instead of hardcoding credentials:

1. Create a `.env` file in your project root:
```bash
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-16-char-app-password
```

2. Update `settings.py`:
```python
import os
from dotenv import load_dotenv

load_dotenv()

EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = os.getenv('EMAIL_HOST_USER')
EMAIL_HOST_PASSWORD = os.getenv('EMAIL_HOST_PASSWORD')
DEFAULT_FROM_EMAIL = f'CarPool <{os.getenv("EMAIL_HOST_USER")}>'
```

3. Install python-dotenv:
```bash
pip install python-dotenv
```

## Step 5: Test Email Configuration

Create a simple test to verify your email setup:

```python
# In Django shell: python manage.py shell
from django.core.mail import send_mail
from django.conf import settings

send_mail(
    'Test Email',
    'This is a test email from Django CarPool.',
    settings.DEFAULT_FROM_EMAIL,
    ['recipient@example.com'],
    fail_silently=False,
)
```

## Step 6: Security Considerations

1. **Never commit credentials** to version control
2. Add `.env` to your `.gitignore` file:
```bash
echo ".env" >> .gitignore
```

3. **Use different credentials** for development and production
4. **Monitor your Gmail account** for unusual activity

## Troubleshooting

### Common Issues:

1. **"Authentication failed"**
   - Verify 2FA is enabled
   - Double-check the app password (no spaces)
   - Ensure you're using the app password, not your regular Gmail password

2. **"SMTPAuthenticationError"**
   - Check if "Less secure app access" is disabled (it should be)
   - Verify the email address is correct
   - Try generating a new app password

3. **"Connection timed out"**
   - Check your internet connection
   - Verify EMAIL_PORT is 587 and EMAIL_USE_TLS is True
   - Some networks block SMTP ports

4. **"Server not found"**
   - Verify EMAIL_HOST is 'smtp.gmail.com'
   - Check DNS settings

### Testing Commands:

```bash
# Test email configuration
python manage.py shell
>>> from django.core.mail import send_mail
>>> send_mail('Test', 'Test message', 'from@gmail.com', ['to@example.com'])

# Check email backend
>>> from django.conf import settings
>>> print(settings.EMAIL_BACKEND)
>>> print(settings.EMAIL_HOST_USER)
```

## Alternative: Development Mode

For development/testing, you can use console backend to see emails in terminal:

```python
# Development settings
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
```

## Production Deployment

For production:
1. Use environment variables
2. Consider using services like SendGrid, Mailgun, or AWS SES for better deliverability
3. Set up proper DNS records (SPF, DKIM, DMARC)
4. Monitor email delivery rates

## Support

If you encounter issues:
1. Check Django logs for detailed error messages
2. Verify Gmail account security settings
3. Test with a simple email first
4. Consider using Django's email testing tools

---

**Security Note**: App passwords provide the same access as your regular password. Keep them secure and revoke them when no longer needed.