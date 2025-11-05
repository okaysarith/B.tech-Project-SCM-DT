import google.generativeai as genai
import json 
import os
import logging
from datetime import datetime,timedelta
from dotenv import load_dotenv
from typing import Dict,Any,List



load_dotenv()

class Chatbot():
    def __init__(self):
        api_key = os.getenv("GOOGLE_API_KEY")

        genai.configure(api_key=api_key)

        self.model = genai.GenerativeModel("gemini-1.5-flash-latest")

    def chat(self,user_query):
            prompt = f"You are a Supply Chain Mangagement expert of a mobile company in every department and you answer queries. Query: {user_query}"

            response =self.model.generate_content(prompt,  
                generation_config=genai.types.GenerationConfig(
                temperature=0.1,
                max_output_tokens=800,response_mime_type="application/json"))
            return response.text
    
if __name__== "__main__":
    bot = Chatbot()
    user_query = input("Ask your SCM question \n\n:")
    if user_query == "Start the inventory agent":
        from workflow_demo import DemoMaterialWorkflow
        agent = DemoMaterialWorkflow()
        print("your agent has started")
        import asyncio
        asyncio.run(agent.run_demo())
    else:
        response = bot.chat(user_query=user_query)
        print("Model's answer:",response)      
    
          
     