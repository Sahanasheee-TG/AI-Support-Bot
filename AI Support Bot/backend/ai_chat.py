from groq import Groq
import config
import os

class ChatBot:
    def __init__(self):
        os.environ["GROQ_API_KEY"] = config.GROQ_API_KEY
        self.client = Groq()
        self.history = []
    
    def get_response(self, message):
        try:
            self.history.append({"role": "user", "content": message})
            response = self.client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=self.history
            )
            bot_message = response.choices[0].message.content
            self.history.append({"role": "assistant", "content": bot_message})
            return bot_message
        except Exception as e:
            return f"Error: {str(e)}"
    
    def reset_chat(self):
        self.history = []

chatbot = ChatBot()