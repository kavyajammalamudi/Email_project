# import streamlit as st
# import google.generativeai as genai
# import smtplib
# from email.mime.text import MIMEText
# from email.mime.multipart import MIMEMultipart
# from dotenv import load_dotenv
# import os

# # -------------------------------
# # 🌱 Load environment variables
# # -------------------------------
# load_dotenv()
# api_key = os.getenv("GEMINI_API_KEY")
# sender_email = os.getenv("SENDER_EMAIL")
# sender_password = os.getenv("SENDER_PASSWORD")

# # -------------------------------
# # 🌟 Gemini Configuration
# # -------------------------------
# genai.configure(api_key=api_key)
# model = genai.GenerativeModel("gemini-2.5-flash")

# # -------------------------------
# # 🧠 Streamlit App
# # -------------------------------
# st.set_page_config(page_title="AI Email Sender", page_icon="📧", layout="centered")
# st.title(" AI-Based Automatic Email Sender")

# st.write("Generate and send professional emails automatically using Google Gemini.")

# # Input fields
# point = st.text_area("Enter a point or idea for your email:")
# subject = st.text_input(" Email Subject:")
# receiver_emails = st.text_area(" Receiver Emails (comma separated):")

# # -------------------------------
# # ✨ Generate Email
# # -------------------------------
# if st.button("Generate Email"):
#     if not point.strip():
#         st.warning(" Please enter a point first.")
#     else:
#         with st.spinner("Generating email using Gemini..."):
#             prompt = f"Write a professional and polite email about: {point}"
#             response = model.generate_content(prompt)
#             email_text = response.text

#         st.success(" Email generated successfully!")
#         st.text_area("Generated Email:", email_text, height=300)

#         st.session_state["email_text"] = email_text
#         st.session_state["subject"] = subject or "AI Generated Email"

# # -------------------------------
# # 📤 Send Email
# # -------------------------------
# if st.button("Send Email"):
#     if "email_text" not in st.session_state:
#         st.warning(" Please generate the email first.")
#     elif not receiver_emails:
#         st.warning(" Please enter at least one receiver email.")
#     else:
#         try:
#             msg = MIMEMultipart()
#             msg["From"] = sender_email
#             msg["To"] = receiver_emails
#             msg["Subject"] = st.session_state["subject"]
#             msg.attach(MIMEText(st.session_state["email_text"], "plain"))

#             # Gmail SMTP connection
#             with smtplib.SMTP("smtp.gmail.com", 587) as server:
#                 server.starttls()
#                 server.login(sender_email, sender_password)
#                 server.sendmail(sender_email, receiver_emails.split(","), msg.as_string())

#             st.success(" Email sent successfully!")
#         except Exception as e:
#             st.error(f" Failed to send email: {e}")






import streamlit as st
import google.generativeai as genai
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv
import os
import re

# -------------------------------
# 🌱 Load environment variables
# -------------------------------
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
sender_email = os.getenv("SENDER_EMAIL")
sender_password = os.getenv("SENDER_PASSWORD")

# -------------------------------
# 🌟 Gemini Configuration
# -------------------------------
genai.configure(api_key=api_key)
model = genai.GenerativeModel("gemini-2.5-flash")

# -------------------------------
# 🧠 Streamlit App
# -------------------------------
st.set_page_config(page_title="AI Email Sender", page_icon="📧", layout="centered")
st.title("AI-Based Automatic Email Sender")

st.write("Generate and send personalized professional emails using Google Gemini.")

# Input fields
point = st.text_area("Enter a point or idea for your email:")
subject = st.text_input("Email Subject:")
receiver_emails = st.text_area("Receiver Emails (comma separated):")

# -------------------------------
# ✨ Generate Email
# -------------------------------
if st.button("Generate Email"):
    if not point.strip():
        st.warning("Please enter a point first.")
    else:
        with st.spinner("Generating email using Gemini..."):
            prompt = (
                f"Write a professional and polite email about: {point}. "
                "The email should start with 'Dear [Name],' and end exactly with 'Thanks and Regards,'. "
                "Do not include any extra placeholders like [Manager's Name], [Project Name], or dates. "
                "Write it as a finalized, real email ready to send. "
                "Keep the subject line general and clean, not containing dates or placeholders."
            )
            response = model.generate_content(prompt)
            email_text = response.text

            #  Clean up: Remove anything after 'Thanks and Regards,'
            cleaned_email = re.split(r"(?i)thanks and regards,?", email_text)[0].strip()
            email_text = f"{cleaned_email}\n\nThanks and Regards,"

        st.success("✅ Email generated successfully!")

        st.session_state["email_text"] = email_text
        st.session_state["subject"] = subject or "Project Update"

        st.text_area("Generated Email:", email_text, height=400)

# -------------------------------
# 📤 Send Personalized Emails
# -------------------------------
if st.button("Send Email"):
    if "email_text" not in st.session_state:
        st.warning("Please generate the email first.")
    elif not receiver_emails.strip():
        st.warning("Please enter at least one receiver email.")
    else:
        try:
            recipients = [email.strip() for email in receiver_emails.split(",") if email.strip()]
            for recipient in recipients:
                # Extract first name from email ID
                email_name_part = recipient.split("@")[0]
                first_name = email_name_part.replace(".", " ").replace("_", " ").split()[0].title()

                # Personalize greeting and signature
                email_text = st.session_state["email_text"]

                # Replace "Dear [Name]" or generic "Dear"
                if "Dear [Name]" in email_text:
                    personalized_email = email_text.replace("Dear [Name]", f"Dear {first_name},")
                elif "Dear" in email_text:
                    personalized_email = re.sub(r"Dear\s*,?", f"Dear {first_name},", email_text, flags=re.IGNORECASE)
                else:
                    personalized_email = f"Dear {first_name},\n\n{email_text}"

                # Add first name under "Thanks and Regards,"
                personalized_email = personalized_email.replace(
                    "Thanks and Regards,", f"Thanks and Regards,\n{first_name}"
                )

                # Compose the email
                msg = MIMEMultipart()
                msg["From"] = sender_email
                msg["To"] = recipient
                msg["Subject"] = st.session_state["subject"]
                msg.attach(MIMEText(personalized_email, "plain"))

                # Send via Gmail SMTP
                with smtplib.SMTP("smtp.gmail.com", 587) as server:
                    server.starttls()
                    server.login(sender_email, sender_password)
                    server.sendmail(sender_email, recipient, msg.as_string())

            st.success("✅ Emails sent successfully with personalized greeting and clean subject!")

        except Exception as e:
            st.error(f"Failed to send email: {e}")
