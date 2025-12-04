# send_test_email.py

import smtplib

# Replace these with your real email and app password
sender = 'micahmondison9@gmail.com'
receiver = 'micahmondison9@gmail.com'
password = 'mbsrelacfahduouu'  # App password from Google

# Connect to Gmail's SMTP server
server = smtplib.SMTP('smtp.gmail.com', 587)
server.starttls()  # Upgrade the connection to secure
server.login(sender, password)

# Compose your message
subject = "Test Email from Python"
body = "This is a test email sent using SMTP from a plain Python file."

# Note: Two newlines (\n\n) separate subject from body
message = f"Subject: {subject}\n\n{body}"

# Send the email
server.sendmail(sender, receiver, message)

print("Email sent successfully!")

# Disconnect
server.quit()