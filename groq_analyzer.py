from groq import Groq
import json
import re
import os

class GroqAnalyzer:
    def __init__(self, api_key):
        # Prefer the key passed in; fall back to environment variable
        resolved_key = api_key or os.getenv("Api key here")
        if not resolved_key:
            raise ValueError("Groq API key not provided. Set it in the UI or GROQ_API_KEY env var.")

        self.client = Groq(api_key=resolved_key)
    
    def analyze_resume(self, resume_text, job_description):
        prompt = f"""
        Analyze the following resume against the job description and provide a detailed assessment.
        
        Job Description:
        {job_description}
        
        Resume:
        {resume_text}
        
        Please provide your analysis in the following JSON format exactly:
        {{
            "score": <number between 0-100>,
            "strengths": ["strength1", "strength2", "strength3"],
            "weaknesses": ["weakness1", "weakness2", "weakness3"],
            "recommendation": "recommend" or "not_recommend",
            "skills_match": ["skill1", "skill2", "skill3"],
            "overall_summary": "detailed summary of the analysis"
        }}
        
        Important: Respond ONLY with valid JSON. Do not include any additional text before or after the JSON.
        """
        
        try:
            response = self.client.chat.completions.create(
                messages=[
                    {"role": "system", "content": "You are an expert HR analyst. Always respond with valid JSON format only."},
                    {"role": "user", "content": prompt}
                ],
                model="openai/gpt-oss-120b",
                temperature=0.3,
                max_tokens=1000
            )
            
            analysis_text = response.choices[0].message.content.strip()
            
            # Try to parse JSON, with improved error handling
            try:
                # Clean the response to extract JSON
                json_match = re.search(r'\{.*\}', analysis_text, re.DOTALL)
                if json_match:
                    json_str = json_match.group(0)
                    analysis_json = json.loads(json_str)
                    
                    # Validate required fields
                    required_fields = ['score', 'strengths', 'weaknesses', 'recommendation', 'skills_match', 'overall_summary']
                    for field in required_fields:
                        if field not in analysis_json:
                            analysis_json[field] = self._get_default_value(field)
                    
                    return analysis_json
                else:
                    return self._parse_text_response(analysis_text)
                    
            except json.JSONDecodeError as e:
                return self._parse_text_response(analysis_text)
                
        except Exception as e:
            return {
                "score": 0,
                "strengths": [],
                "weaknesses": [f"Error in analysis: {str(e)}"],
                "recommendation": "error",
                "skills_match": [],
                "overall_summary": f"Analysis failed: {str(e)}"
            }
    
    def _parse_text_response(self, text):
        """Parse text response when JSON parsing fails"""
        score = 50  # Default score
        strengths = []
        weaknesses = []
        skills_match = []
        recommendation = "manual_review"
        
        # Try to extract score
        score_match = re.search(r'(\d+)[\s\-]*out[\s\-]*of[\s\-]*100|score[\s\-]*:[\s\-]*(\d+)|(\d+)%', text, re.IGNORECASE)
        if score_match:
            for group in score_match.groups():
                if group:
                    score = int(group)
                    break
        
        # Try to extract strengths
        strengths_section = re.search(r'strengths?[:\-]*\s*(.*?)(?=weaknesses?|areas|improvement|$)', text, re.IGNORECASE | re.DOTALL)
        if strengths_section:
            strengths_text = strengths_section.group(1)
            strengths = [s.strip() for s in re.split(r'[•\-\*]|\d+\.', strengths_text) if s.strip()]
        
        # Try to extract weaknesses
        weaknesses_section = re.search(r'weaknesses?|areas?[\s\-]*for[\s\-]*improvement[:\-]*\s*(.*?)(?=recommendation|skills|$)', text, re.IGNORECASE | re.DOTALL)
        if weaknesses_section:
            weaknesses_text = weaknesses_section.group(1)
            weaknesses = [w.strip() for w in re.split(r'[•\-\*]|\d+\.', weaknesses_text) if w.strip()]
        
        # Try to extract skills
        skills_section = re.search(r'skills?[:\-]*\s*(.*?)(?=summary|overall|$)', text, re.IGNORECASE | re.DOTALL)
        if skills_section:
            skills_text = skills_section.group(1)
            skills_match = [s.strip() for s in re.split(r'[•\-\*]|\d+\.', skills_text) if s.strip()]
        
        # Determine recommendation based on score
        if score >= 70:
            recommendation = "recommend"
        elif score >= 50:
            recommendation = "manual_review"
        else:
            recommendation = "not_recommend"
        
        return {
            "score": score,
            "strengths": strengths[:5] if strengths else ["Analysis completed but strengths not clearly identified"],
            "weaknesses": weaknesses[:5] if weaknesses else ["Analysis completed but areas for improvement not clearly identified"],
            "recommendation": recommendation,
            "skills_match": skills_match[:5] if skills_match else ["Skills analysis completed but specific matches not clearly identified"],
            "overall_summary": text[:500] + "..." if len(text) > 500 else text
        }
    
    def _get_default_value(self, field):
        """Get default values for missing fields"""
        defaults = {
            'score': 50,
            'strengths': [],
            'weaknesses': [],
            'recommendation': 'manual_review',
            'skills_match': [],
            'overall_summary': 'Analysis completed'
        }
        return defaults.get(field, '')