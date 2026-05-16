from datetime import datetime, timedelta
from typing import Optional

class UserState:
    def __init__(self, data: dict):
        self._d = data
        if "initialized" not in data:
            data.update({
                "initialized": True,
                "credits": 100,
                "segment": "regular",
                "marketplace": "WB",
                "selected_model": "gpt4",
                "subscription": None,
                "total_requests": 0,
                "joined_at": datetime.now().isoformat(),
            })
    
    @property
    def credits(self) -> int:
        sub = self._d.get("subscription")
        if sub and datetime.fromisoformat(sub["expires_at"]) > datetime.now():
            return sub.get("credits_left", 0)
        return self._d.get("credits", 0)
    
    def deduct_credits(self, amount: int) -> bool:
        if self.credits < amount:
            return False
        sub = self._d.get("subscription")
        if sub and datetime.fromisoformat(sub["expires_at"]) > datetime.now():
            sub["credits_left"] = sub.get("credits_left", 0) - amount
        else:
            self._d["credits"] = self._d.get("credits", 0) - amount
        self._d["total_requests"] = self._d.get("total_requests", 0) + 1
        return True
    
    def add_credits(self, amount: int):
        sub = self._d.get("subscription")
        if sub and datetime.fromisoformat(sub["expires_at"]) > datetime.now():
            sub["credits_left"] = sub.get("credits_left", 0) + amount
        else:
            self._d["credits"] = self._d.get("credits", 0) + amount
    
    def activate_subscription(self, plan_key: str):
        from app.config import Config
        plan = Config.SUBSCRIPTIONS[plan_key]
        expires = datetime.now() + timedelta(days=plan["days"])
        self._d["subscription"] = {
            "plan": plan_key,
            "plan_name": plan["name"],
            "credits_left": plan["credits"],
            "expires_at": expires.isoformat(),
        }
        self._d["credits"] = 0
    
    @property
    def selected_model(self) -> str:
        return self._d.get("selected_model", "gpt4")
    
    @property
    def segment(self) -> str:
        return self._d.get("segment", "regular")
    
    @property
    def market(self) -> str:
        return self._d.get("marketplace", "WB")
