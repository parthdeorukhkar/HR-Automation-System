import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import streamlit as st

class EmailSender:
    def __init__(self, smtp_server, smtp_port, email, password):
        self.smtp_server = smtp_server
        self.smtp_port = smtp_port
        self.email = email
        self.password = password
    
    def send_shortlist_confirmation(self, candidate_email, candidate_name, job_title):
        subject = f"Congratulations! You've been shortlisted for {job_title}"
        
        body = f"""
Dear {candidate_name},

We are pleased to inform you that you have been shortlisted for the position of {job_title}.

Our HR team will contact you soon with further details regarding the next steps in the selection process.

Thank you for your interest in our company.

Best regards,
HR Team
        """
        
        return self._send_email(candidate_email, subject, body)
    
    def send_interview_invitation(self, candidate_email, candidate_name, job_title, interview_date, interview_type):
        subject = f"Interview Invitation - {job_title}"
        
        body = f"""
Dear {candidate_name},

We would like to invite you for an interview for the position of {job_title}.

Interview Details:
Date: {interview_date}
Type: {interview_type}

Please confirm your availability for the scheduled interview.

Best regards,
HR Team
        """
        
        return self._send_email(candidate_email, subject, body)
    
    def test_email_configuration(self):
        """Test email configuration without actually sending an email"""
        try:
            # Validate email addresses
            if not self.email or '@' not in self.email:
                return False, "Invalid sender email"
            
            # Connect to SMTP server
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls()
            
            # Try to login
            try:
                server.login(self.email, self.password)
                server.quit()
                return True, "Email configuration is working!"
            except smtplib.SMTPAuthenticationError:
                server.quit()
                return False, "Authentication failed. Please check your email and password. For Gmail, use an App Password."
            except Exception as e:
                server.quit()
                return False, f"Login failed: {str(e)}"
                
        except smtplib.SMTPConnectError:
            return False, f"Failed to connect to SMTP server {self.smtp_server}:{self.smtp_port}"
        except Exception as e:
            return False, f"Configuration test failed: {str(e)}"
    
    def _send_email(self, to_email, subject, body):
        try:
            # Validate email addresses
            if not to_email or '@' not in to_email:
                st.error(f"Invalid recipient email: {to_email}")
                return False
            
            if not self.email or '@' not in self.email:
                st.error(f"Invalid sender email: {self.email}")
                return False
            
            msg = MIMEMultipart()
            msg['From'] = self.email
            msg['To'] = to_email
            msg['Subject'] = subject
            
            msg.attach(MIMEText(body, 'plain'))
            
            # Connect to SMTP server
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls()
            
            # Login with error handling
            try:
                server.login(self.email, self.password)
            except smtplib.SMTPAuthenticationError:
                st.error("Authentication failed. Please check your email and password. For Gmail, use an App Password instead of your regular password.")
                server.quit()
                return False
            except Exception as e:
                st.error(f"Login failed: {str(e)}")
                server.quit()
                return False
            
            # Send email
            text = msg.as_string()
            server.sendmail(self.email, to_email, text)
            server.quit()
            
            st.success(f"Email sent successfully to {to_email}")
            return True
            
        except smtplib.SMTPConnectError:
            st.error(f"Failed to connect to SMTP server {self.smtp_server}:{self.smtp_port}. Please check your server settings.")
            return False
        except smtplib.SMTPRecipientsRefused:
            st.error(f"Recipient email {to_email} was refused by the server.")
            return False
        except Exception as e:
            st.error(f"Error sending email: {str(e)}")
            return False