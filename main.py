import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import os

# Import custom modules
from database import DatabaseManager
from chatbot import HRChatbot
from groq_analyzer import GroqAnalyzer
from resume_parser import ResumeParser
from email_sender import EmailSender

# Page configuration
st.set_page_config(
    page_title="HR Automation System",
    page_icon="👥",
    layout="wide"
)

def initialize_session_state():
    """Initialize session state variables"""
    if 'db' not in st.session_state:
        st.session_state.db = DatabaseManager()

    if 'groq_api_key' not in st.session_state:
        st.session_state.groq_api_key = ""

    if 'chatbot' not in st.session_state:
        st.session_state.chatbot = None

    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []

def main():
    # Initialize session state
    initialize_session_state()
    
    st.title("🏢 HR Automation System")
    st.markdown("### Streamline your recruitment process with AI-powered resume analysis")
    
    # Sidebar for navigation
    st.sidebar.title("Navigation")
    page = st.sidebar.selectbox("Choose a page", [
        "🏠 Dashboard",
        "📝 Job Management", 
        "👤 Resume Upload",
        "🔍 Resume Analysis",
        "✅ Shortlisting",
        "📧 Email Management",
        "📅 Interview Scheduling",
        "🤖 HR Chatbot",
        "⚙️ Settings"
    ])
    
    # API Key input in sidebar
    st.sidebar.markdown("---")
    st.sidebar.subheader("🔑 API Configuration")
    groq_key = st.sidebar.text_input("Groq API Key", type="password", value=st.session_state.groq_api_key)
    if groq_key:
        st.session_state.groq_api_key = groq_key
        if st.session_state.chatbot is None:
            st.session_state.chatbot = HRChatbot(groq_key, st.session_state.db)
    
    # Page routing
    if page == "🏠 Dashboard":
        show_dashboard()
    elif page == "📝 Job Management":
        show_job_management()
    elif page == "👤 Resume Upload":
        show_resume_upload()
    elif page == "🔍 Resume Analysis":
        show_resume_analysis()
    elif page == "✅ Shortlisting":
        show_shortlisting()
    elif page == "📧 Email Management":
        show_email_management()
    elif page == "📅 Interview Scheduling":
        show_interview_scheduling()
    elif page == "🤖 HR Chatbot":
        show_chatbot()
    elif page == "⚙️ Settings":
        show_settings()

def show_dashboard():
    st.header("📊 Dashboard")
    
    # Get statistics
    candidates = st.session_state.db.get_candidates()
    jobs = st.session_state.db.get_job_descriptions()
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Candidates", len(candidates))
    
    with col2:
        st.metric("Active Jobs", len(jobs))
    
    with col3:
        pending_candidates = [c for c in candidates if c[7] == 'pending']
        st.metric("Pending Reviews", len(pending_candidates))
    
    with col4:
        shortlisted_candidates = [c for c in candidates if c[7] == 'shortlisted']
        st.metric("Shortlisted", len(shortlisted_candidates))
    
    # Recent activity
    st.subheader("📈 Recent Activity")
    if candidates:
        df = pd.DataFrame(candidates, columns=[
            'ID', 'Name', 'Email', 'Phone', 'Resume Text', 'File Path', 'Upload Date', 'Status'
        ])
        df = df[['Name', 'Email', 'Upload Date', 'Status']].head(10)
        st.dataframe(df, use_container_width=True)
    else:
        st.info("No candidates uploaded yet.")

def show_job_management():
    st.header("📝 Job Management")
    
    tab1, tab2 = st.tabs(["Add New Job", "Manage Jobs"])
    
    with tab1:
        st.subheader("Create New Job Description")
        
        job_title = st.text_input("Job Title")
        job_description = st.text_area("Job Description", height=200)
        job_requirements = st.text_area("Requirements & Qualifications", height=150)
        
        if st.button("Save Job Description", type="primary"):
            if job_title and job_description:
                job_id = st.session_state.db.add_job_description(job_title, job_description, job_requirements)
                st.success(f"Job description saved successfully! ID: {job_id}")
            else:
                st.error("Please fill in at least the job title and description.")
    
    with tab2:
        st.subheader("Existing Job Descriptions")
        jobs = st.session_state.db.get_job_descriptions()
        
        if jobs:
            for job in jobs:
                with st.expander(f"{job[1]} (Created: {job[4][:19]})"):
                    st.write("**Description:**")
                    st.write(job[2])
                    st.write("**Requirements:**")
                    st.write(job[3] if job[3] else "No specific requirements listed")
        else:
            st.info("No job descriptions created yet.")

def show_resume_upload():
    st.header("👤 Resume Upload")
    
    st.subheader("Upload Candidate Resume")
    
    col1, col2 = st.columns(2)
    
    with col1:
        candidate_name = st.text_input("Candidate Name")
        candidate_email = st.text_input("Email Address")
    
    with col2:
        candidate_phone = st.text_input("Phone Number")
        uploaded_file = st.file_uploader("Upload Resume", type=['pdf', 'docx'])
    
    if uploaded_file is not None:
        st.success(f"File uploaded: {uploaded_file.name}")
        
        # Extract text from resume
        resume_text = ResumeParser.extract_text_from_file(uploaded_file)
        
        with st.expander("Preview Resume Text"):
            st.text_area("Extracted Text", resume_text, height=200, disabled=True)
        
        if st.button("Save Candidate", type="primary"):
            if candidate_name and candidate_email:
                # Save file (in production, save to proper file storage)
                file_path = f"resumes/{uploaded_file.name}"
                
                candidate_id = st.session_state.db.add_candidate(
                    candidate_name, candidate_email, candidate_phone, 
                    resume_text, file_path
                )
                st.success(f"Candidate saved successfully! ID: {candidate_id}")
            else:
                st.error("Please provide at least candidate name and email.")

def show_resume_analysis():
    st.header("🔍 Resume Analysis")
    
    if not st.session_state.groq_api_key:
        st.warning("Please enter your Groq API key in the sidebar to use analysis features.")
        return
    
    jobs = st.session_state.db.get_job_descriptions()
    candidates = st.session_state.db.get_candidates()
    
    if not jobs:
        st.warning("Please create at least one job description first.")
        return
    
    if not candidates:
        st.warning("Please upload at least one candidate resume first.")
        return
    
    col1, col2 = st.columns(2)
    
    with col1:
        selected_job = st.selectbox(
            "Select Job Description",
            jobs,
            format_func=lambda x: x[1]
        )
    
    with col2:
        selected_candidate = st.selectbox(
            "Select Candidate",
            candidates,
            format_func=lambda x: f"{x[1]} ({x[2]})"
        )
    
    if st.button("Analyze Resume", type="primary"):
        if selected_job and selected_candidate:
            analyzer = GroqAnalyzer(st.session_state.groq_api_key)
            
            with st.spinner("Analyzing resume..."):
                job_desc = f"{selected_job[2]}\n\nRequirements:\n{selected_job[3] or 'No specific requirements'}"
                analysis = analyzer.analyze_resume(selected_candidate[4], job_desc)
            
            # Display results
            st.subheader("📊 Analysis Results")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                score = analysis.get('score', 0)
                st.metric("Compatibility Score", f"{score}/100")
            
            with col2:
                recommendation = analysis.get('recommendation', 'unknown')
                color = "green" if recommendation == "recommend" else "red"
                st.markdown(f"**Recommendation:** :{color}[{recommendation.replace('_', ' ').title()}]")
            
            with col3:
                shortlist = score >= 70 and recommendation == "recommend"
                st.markdown(f"**Auto-Shortlist:** {'✅ Yes' if shortlist else '❌ No'}")
            
            # Detailed analysis
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("💪 Strengths")
                for strength in analysis.get('strengths', []):
                    st.write(f"• {strength}")
            
            with col2:
                st.subheader("⚠️ Areas for Improvement")
                for weakness in analysis.get('weaknesses', []):
                    st.write(f"• {weakness}")
            
            st.subheader("🎯 Skills Match")
            skills = analysis.get('skills_match', [])
            if skills:
                st.write(", ".join(skills))
            else:
                st.write("No specific skills identified")
            
            st.subheader("📝 Overall Summary")
            st.write(analysis.get('overall_summary', 'No summary available'))
            
            # Save analysis
            analysis_id = st.session_state.db.save_analysis_result(
                selected_candidate[0], selected_job[0], score,
                str(analysis), shortlist
            )
            
            if shortlist:
                st.session_state.db.update_candidate_status(selected_candidate[0], 'shortlisted')
                st.success("Candidate automatically shortlisted!")

def show_shortlisting():
    st.header("✅ Shortlisting Management")
    
    jobs = st.session_state.db.get_job_descriptions()
    
    if not jobs:
        st.warning("No job descriptions available.")
        return
    
    selected_job = st.selectbox(
        "Select Job Position",
        jobs,
        format_func=lambda x: x[1]
    )
    
    if selected_job:
        shortlisted = st.session_state.db.get_shortlisted_candidates(selected_job[0])
        
        st.subheader(f"Shortlisted Candidates for: {selected_job[1]}")
        
        if shortlisted:
            for candidate in shortlisted:
                with st.expander(f"{candidate[1]} - Score: {candidate[8]}/100"):
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.write(f"**Email:** {candidate[2]}")
                        st.write(f"**Phone:** {candidate[3] or 'Not provided'}")
                        st.write(f"**Status:** {candidate[7]}")
                    
                    with col2:
                        st.write(f"**Analysis Score:** {candidate[8]}/100")
                        st.write("**Analysis Summary:**")
                        st.write(candidate[9][:200] + "..." if len(candidate[9]) > 200 else candidate[9])
        else:
            st.info("No candidates shortlisted for this position yet.")

def show_email_management():
    st.header("📧 Email Management")
    
    st.subheader("Email Configuration")
    
    # Add helpful information about Gmail setup
    with st.expander("ℹ️ Gmail Setup Instructions"):
        st.markdown("""
        **To use Gmail for sending emails:**
        
        1. **Enable 2-Factor Authentication** on your Gmail account
        2. **Generate an App Password:**
           - Go to Google Account settings
           - Security → 2-Step Verification → App passwords
           - Generate a new app password for "Mail"
        3. **Use the app password** (not your regular Gmail password)
        
        **Alternative: Use other email providers** like Outlook, Yahoo, or your company email
        """)
    
    col1, col2 = st.columns(2)
    
    with col1:
        smtp_server = st.text_input("SMTP Server", value="smtp.gmail.com", help="Common servers: smtp.gmail.com, smtp.outlook.com, smtp.yahoo.com")
        smtp_port = st.number_input("SMTP Port", value=587, help="Common ports: 587 (TLS), 465 (SSL)")
    
    with col2:
        sender_email = st.text_input("Sender Email", help="Your email address")
        sender_password = st.text_input("Password/App Password", type="password", help="For Gmail, use an App Password")
    
    # Test email configuration
    if sender_email and sender_password:
        if st.button("Test Email Configuration", type="secondary"):
            try:
                email_sender = EmailSender(smtp_server, smtp_port, sender_email, sender_password)
                success, message = email_sender.test_email_configuration()
                if success:
                    st.success(message)
                else:
                    st.error(message)
            except Exception as e:
                st.error(f"Configuration test failed: {str(e)}")
    
    if sender_email and sender_password:
        email_sender = EmailSender(smtp_server, smtp_port, sender_email, sender_password)
        
        st.subheader("Send Notifications")
        
        jobs = st.session_state.db.get_job_descriptions()
        if jobs:
            selected_job = st.selectbox(
                "Select Job Position",
                jobs,
                format_func=lambda x: x[1]
            )
            
            if selected_job:
                shortlisted = st.session_state.db.get_shortlisted_candidates(selected_job[0])
                
                if shortlisted:
                    st.write(f"Found {len(shortlisted)} shortlisted candidates")
                    
                    # Show candidates before sending
                    with st.expander("View Shortlisted Candidates"):
                        for i, candidate in enumerate(shortlisted, 1):
                            st.write(f"{i}. **{candidate[1]}** ({candidate[2]}) - Score: {candidate[8]}/100")
                    
                    if st.button("Send Shortlist Confirmation Emails", type="primary"):
                        success_count = 0
                        failed_emails = []
                        
                        with st.spinner("Sending emails..."):
                            for candidate in shortlisted:
                                try:
                                    success = email_sender.send_shortlist_confirmation(
                                        candidate[2], candidate[1], selected_job[1]
                                    )
                                    if success:
                                        success_count += 1
                                    else:
                                        failed_emails.append(candidate[2])
                                except Exception as e:
                                    st.error(f"Failed to send email to {candidate[2]}: {str(e)}")
                                    failed_emails.append(candidate[2])
                        
                        if success_count > 0:
                            st.success(f"✅ Successfully sent {success_count}/{len(shortlisted)} emails")
                        
                        if failed_emails:
                            st.error(f"❌ Failed to send emails to: {', '.join(failed_emails)}")
                            
                        # Show detailed results
                        if success_count == len(shortlisted):
                            st.balloons()
                else:
                    st.info("No shortlisted candidates for this position.")
        else:
            st.warning("No job descriptions available. Please create a job description first.")
    else:
        st.warning("Please configure email settings to send notifications.")

def show_interview_scheduling():
    st.header("📅 Interview Scheduling")
    
    jobs = st.session_state.db.get_job_descriptions()
    
    if not jobs:
        st.warning("No job descriptions available.")
        return
    
    selected_job = st.selectbox(
        "Select Job Position",
        jobs,
        format_func=lambda x: x[1]
    )
    
    if selected_job:
        shortlisted = st.session_state.db.get_shortlisted_candidates(selected_job[0])
        
        if shortlisted:
            st.subheader("Schedule Interviews")
            
            selected_candidate = st.selectbox(
                "Select Candidate",
                shortlisted,
                format_func=lambda x: f"{x[1]} ({x[2]})"
            )
            
            col1, col2 = st.columns(2)
            
            with col1:
                interview_date = st.date_input("Interview Date", min_value=datetime.now().date())
                interview_time = st.time_input("Interview Time")
            
            with col2:
                interview_type = st.selectbox("Interview Type", [
                    "Phone Screening",
                    "Video Interview", 
                    "In-Person Interview",
                    "Technical Round",
                    "HR Round",
                    "Final Round"
                ])
                notes = st.text_area("Notes")
            
            if st.button("Schedule Interview", type="primary"):
                interview_datetime = datetime.combine(interview_date, interview_time)
                
                # In a real implementation, save to interviews table
                st.success(f"Interview scheduled for {selected_candidate[1]} on {interview_datetime}")
                
                # Update candidate status
                st.session_state.db.update_candidate_status(selected_candidate[0], 'interview_scheduled')
        else:
            st.info("No shortlisted candidates available for scheduling.")

def show_chatbot():
    st.header("🤖 HR Assistant Chatbot")
    
    if not st.session_state.groq_api_key:
        st.warning("Please enter your Groq API key in the sidebar to use the chatbot.")
        return
    
    # Display chat history
    for message in st.session_state.chat_history:
        if message['role'] == 'user':
            st.chat_message("user").write(message['content'])
        else:
            st.chat_message("assistant").write(message['content'])
    
    # Chat input
    user_input = st.chat_input("Ask me anything about the HR system...")
    
    if user_input:
        # Add user message to history
        st.session_state.chat_history.append({'role': 'user', 'content': user_input})
        st.chat_message("user").write(user_input)
        
        # Get context about the system
        candidates_count = len(st.session_state.db.get_candidates())
        jobs_count = len(st.session_state.db.get_job_descriptions())
        context = f"System has {candidates_count} candidates and {jobs_count} job descriptions."
        
        # Get bot response
        if st.session_state.chatbot:
            response = st.session_state.chatbot.get_response(user_input, context)
            
            # Add bot response to history
            st.session_state.chat_history.append({'role': 'assistant', 'content': response})
            st.chat_message("assistant").write(response)
        else:
            st.error("Chatbot not initialized. Please check your API key.")
    
    # Clear chat button
    if st.button("Clear Chat History"):
        st.session_state.chat_history = []
        st.rerun()

def show_settings():
    st.header("⚙️ System Settings")
    
    st.subheader("🔧 Configuration")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**Analysis Settings**")
        shortlist_threshold = st.slider("Auto-shortlist Score Threshold", 0, 100, 70)
        
        st.write("**Email Templates**")
        shortlist_template = st.text_area(
            "Shortlist Email Template",
            value="""Dear {candidate_name},

We are pleased to inform you that you have been shortlisted for the position of {job_title}.

Our HR team will contact you soon with further details.

Best regards,
HR Team""",
            height=150
        )
    
    with col2:
        st.write("**System Information**")
        candidates_count = len(st.session_state.db.get_candidates())
        jobs_count = len(st.session_state.db.get_job_descriptions())
        
        st.info(f"📊 Database Statistics:\n- Candidates: {candidates_count}\n- Job Descriptions: {jobs_count}")
        
        st.write("**Database Management**")
        if st.button("Export Data", type="secondary"):
            # Export functionality
            candidates = st.session_state.db.get_candidates()
            if candidates:
                df = pd.DataFrame(candidates, columns=[
                    'ID', 'Name', 'Email', 'Phone', 'Resume Text', 
                    'File Path', 'Upload Date', 'Status'
                ])
                csv = df.to_csv(index=False)
                st.download_button(
                    label="Download CSV",
                    data=csv,
                    file_name=f"hr_data_{datetime.now().strftime('%Y%m%d')}.csv",
                    mime="text/csv"
                )
        
        if st.button("Clear All Data", type="secondary"):
            if st.checkbox("I understand this will delete all data"):
                # In production, implement proper data clearing
                st.warning("Data clearing would be implemented here")
    
    st.subheader("📋 System Status")
    
    status_col1, status_col2, status_col3 = st.columns(3)
    
    with status_col1:
        db_status = "🟢 Connected" if st.session_state.db else "🔴 Disconnected"
        st.write(f"**Database:** {db_status}")
    
    with status_col2:
        api_status = "🟢 Connected" if st.session_state.groq_api_key else "🔴 Not Configured"
        st.write(f"**Groq API:** {api_status}")
    
    with status_col3:
        chatbot_status = "🟢 Active" if st.session_state.chatbot else "🔴 Inactive"
        st.write(f"**Chatbot:** {chatbot_status}")

if __name__ == "__main__":
    main()