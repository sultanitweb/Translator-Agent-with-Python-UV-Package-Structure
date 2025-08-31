import requests
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class GeminiConnection:
    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY")
        self.base_url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:generateContent"
        self.headers = {'Content-Type': 'application/json'}
        
    def translate_text(self, text, source_lang, target_lang):
        """Translate text using Gemini API"""
        if not self.api_key or self.api_key == "your_gemini_api_key_here":
            return "Error: Please set your GEMINI_API_KEY in the .env file"
            
        if not text.strip():
            return "Please enter text to translate."
        
        if source_lang == target_lang:
            return "Source and target languages are the same."
        
        try:
            # Create the prompt for translation
            prompt = f"Translate the following text from {source_lang} to {target_lang}: {text}"
            
            # Prepare the request data
            data = {
                "contents": [
                    {
                        "parts": [
                            {
                                "text": prompt
                            }
                        ]
                    }
                ]
            }
            
            # Make the API request
            url = f"{self.base_url}?key={self.api_key}"
            response = requests.post(url, headers=self.headers, json=data)
            
            if response.status_code == 200:
                # Parse the response
                result = response.json()
                translated_text = result['candidates'][0]['content']['parts'][0]['text']
                return translated_text
            else:
                return f"Error: API request failed with status code {response.status_code}"
                
        except Exception as e:
            return f"An error occurred: {str(e)}"