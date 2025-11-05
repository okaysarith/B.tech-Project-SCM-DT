import google.generativeai as genai
import json 
import os
import logging
from datetime import datetime,timedelta
from dotenv import load_dotenv
from typing import Dict,Any,List



load_dotenv()

class MaterialManagerAgent():
    def __init__(self):
        #"Initialize AI agent with Google AI Studio"
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("GOOGLE_API_KEY environment variable not set")
        
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-1.5-flash-latest')
        self.logger = logging.getLogger(__name__)

    def make_reorder_decision(self, inventory_situation: Dict[str, Any]) -> Dict[str, Any]:
        #This is the core func that takes in data and makes decision

        prompt = f"""You are an ai material manager for a manufacturing supply chain .Analyse this inventory situation.
        CURRENT SITUATION:
        - Product: {inventory_situation.get('product_name',0)}
        - Digital Twin ID: {inventory_situation.get('twin_id',0)}
        - Current Stock: {inventory_situation.get('current_stock',0)} units
        - Reorder Point: {inventory_situation.get('reorder_point',0)} units
        - Daily Usage Rate: {inventory_situation.get('daily_usage',0)} units/day
        - Lead Time: {inventory_situation.get('lead_time_days',0)} days
        - Last Order: {inventory_situation.get('last_order_date', 'Never')}

        VENDOR OPTIONS:
        {json.dumps(inventory_situation.get('vendors', []), indent=2)}

        RECENT USAGE PATTERN:
        {json.dumps(inventory_situation.get('usage_history', []), indent=2)}

        Analyze and respond with JSON:
        {{
            "should_reorder": true/false,
            "recommended_quantity": integer,
            "selected_vendor": "vendor_id", 
            "urgency_level": "LOW/MEDIUM/HIGH/CRITICAL",
            "reasoning": "detailed explanation",
            "estimated_cost": float,
            "estimated_delivery": "date",
            "risk_assessment": "potential risks",
            "backup_plan": "alternative if primary fails"
        }}

        Consider:
        1. Will current stock last until delivery?
        2. Which vendor offers best value (price + reliability + speed)?
        3. What quantity minimizes total cost while ensuring availability?
        4. What could go wrong and how to mitigate?
        
        """

        try:
            response =self.model.generate_content(
                prompt,  
                generation_config=genai.types.GenerationConfig(
                temperature=0.1,
                max_output_tokens=800,response_mime_type="application/json"
            )
            )

            return self._parse_decision(response.text,inventory_situation)
        except Exception as e:

            self.logger.error(f"Ai deciosion is failed: {str(e)}")
            return self._fallback_decision(inventory_situation)
    #Private methods -always starts with underscore     
    def _parse_decision(self, response_text: str, situation: Dict) -> Dict[str, Any]:
        try:
            import re
            json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
            if json_match:
                decision = json.laods(json_match.group())
                decision["decision_timestamp"] = datetime.now().isoformat()
                decision["ai_model"] = "gemini-2.0-flash-exp"
                return decision
            else:
                self.logger.error("No JSON object found in the response")
                return self._fallback_decision(situation)
        except:
            pass 

        return self._fallback_decision(situation)
    
    def _fallback_decision(self,situation:Dict)->Dict[str,Any]:
        #Simple rule based fallback
        current_stock = situation.get("current_stock",0)
        reorder_point = situation.get("reorder_point",50)
        

        return {
            "should_reorder": current_stock <= reorder_point,
            "recommended_quantity": max(100, situation.get('daily_usage', 10) * 7),
            "selected_vendor": "primary_vendor",
            "urgency_level": "HIGH" if current_stock < reorder_point * 0.5 else "MEDIUM",
            "reasoning": f"Fallback logic: Stock {current_stock} vs reorder point {reorder_point}",
            "estimated_cost": 1000.0,
            "estimated_delivery": None,
            "risk_assessment": "AI unavailable - using basic rules",
            "backup_plan": "Monitor inventory closely"
        }


