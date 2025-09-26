from groq_analyzer import GroqAnalyzer

class HRChatbot:
    def __init__(self, groq_api_key, db_manager):
        self.analyzer = GroqAnalyzer(groq_api_key)
        self.db = db_manager
    
    def get_response(self, user_message, context=""):
        prompt = f"""
        You are an HR assistant chatbot for an automated recruitment system. 
        
        System Context: {context}
        
        User Message: {user_message}
        
        Provide helpful responses about:
        - Resume submission process
        - Job application status
        - Interview scheduling
        - General HR queries
        
        Be professional, helpful, and concise.
        """
        
        try:
            response = self.analyzer.client.chat.completions.create(
                messages=[
                    {"role": "system", "content": "You are a helpful HR assistant chatbot."},
                    {"role": "user", "content": prompt}
                ],
                model="openai/gpt-oss-120b",
                temperature=0.7,
                max_tokens=500
            )
            
            return response.choices[0].message.content
        except Exception as e:
            return f"I apologize, but I'm experiencing technical difficulties. Please try again later. Error: {str(e)}"