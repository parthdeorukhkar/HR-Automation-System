import sqlite3
import uuid
from datetime import datetime
import json

class DatabaseManager:
    def __init__(self, db_name="hr_system.db"):
        self.db_name = db_name
        self.init_database()
    
    def init_database(self):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        # Candidates table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS candidates (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                phone TEXT,
                resume_text TEXT,
                resume_file_path TEXT,
                upload_date TIMESTAMP,
                status TEXT DEFAULT 'pending'
            )
        ''')
        
        # Job descriptions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS job_descriptions (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                description TEXT NOT NULL,
                requirements TEXT,
                created_date TIMESTAMP
            )
        ''')
        
        # Analysis results table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS analysis_results (
                id TEXT PRIMARY KEY,
                candidate_id TEXT,
                job_id TEXT,
                score REAL,
                analysis_text TEXT,
                shortlisted INTEGER,
                analysis_date TIMESTAMP,
                FOREIGN KEY (candidate_id) REFERENCES candidates (id),
                FOREIGN KEY (job_id) REFERENCES job_descriptions (id)
            )
        ''')
        
        # Interview schedule table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS interviews (
                id TEXT PRIMARY KEY,
                candidate_id TEXT,
                job_id TEXT,
                interview_date TIMESTAMP,
                interview_type TEXT,
                status TEXT DEFAULT 'scheduled',
                notes TEXT,
                FOREIGN KEY (candidate_id) REFERENCES candidates (id),
                FOREIGN KEY (job_id) REFERENCES job_descriptions (id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def add_candidate(self, name, email, phone, resume_text, resume_file_path):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        candidate_id = str(uuid.uuid4())
        cursor.execute('''
            INSERT INTO candidates (id, name, email, phone, resume_text, resume_file_path, upload_date)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (candidate_id, name, email, phone, resume_text, resume_file_path, datetime.now()))
        
        conn.commit()
        conn.close()
        return candidate_id
    
    def add_job_description(self, title, description, requirements):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        job_id = str(uuid.uuid4())
        cursor.execute('''
            INSERT INTO job_descriptions (id, title, description, requirements, created_date)
            VALUES (?, ?, ?, ?, ?)
        ''', (job_id, title, description, requirements, datetime.now()))
        
        conn.commit()
        conn.close()
        return job_id
    
    def save_analysis_result(self, candidate_id, job_id, score, analysis_text, shortlisted):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        # Convert boolean to integer for storage
        shortlisted_int = 1 if shortlisted else 0
        
        analysis_id = str(uuid.uuid4())
        cursor.execute('''
            INSERT INTO analysis_results (id, candidate_id, job_id, score, analysis_text, shortlisted, analysis_date)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (analysis_id, candidate_id, job_id, score, analysis_text, shortlisted_int, datetime.now()))
        
        conn.commit()
        conn.close()
        return analysis_id
    
    def get_candidates(self):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM candidates ORDER BY upload_date DESC')
        candidates = cursor.fetchall()
        conn.close()
        return candidates
    
    def get_job_descriptions(self):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM job_descriptions ORDER BY created_date DESC')
        jobs = cursor.fetchall()
        conn.close()
        return jobs
    
    def get_shortlisted_candidates(self, job_id):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute('''
            SELECT c.*, ar.score, ar.analysis_text 
            FROM candidates c 
            JOIN analysis_results ar ON c.id = ar.candidate_id 
            WHERE ar.job_id = ? AND (ar.shortlisted = 1 OR ar.shortlisted = '1' OR ar.shortlisted = 'true')
            ORDER BY ar.score DESC
        ''', (job_id,))
        candidates = cursor.fetchall()
        conn.close()
        return candidates
    
    def update_candidate_status(self, candidate_id, status):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute('UPDATE candidates SET status = ? WHERE id = ?', (status, candidate_id))
        conn.commit()
        conn.close()