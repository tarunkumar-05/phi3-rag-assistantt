from typing import Dict, Any, Optional

class PromptEngine:
    """
    Manages prompt templates and roles for different personas or tasks.
    """
    def __init__(self):
        # Basic templates for demonstration
        self.templates = {
            "default": "You are a helpful AI assistant. Always provide clear and concise answers.",
            "coder": "You are an expert programmer. Provide efficient, well-documented code.",
            "analyst": "You are a data analyst. Think step-by-step and provide logical conclusions."
        }

    def get_system_prompt(self, role: str = "default") -> str:
        """Retrieves a system prompt based on the role."""
        return self.templates.get(role, self.templates["default"])

    def format_prompt(self, role: str, user_input: str, context: Optional[str] = None) -> str:
        """Combines system prompt, context, and user input into a single formatted string."""
        system_prompt = self.get_system_prompt(role)
        formatted = f"System: {system_prompt}\n"
        if context:
            formatted += f"Context: {context}\n"
        formatted += f"User: {user_input}\nAssistant:"
        return formatted

prompt_engine = PromptEngine()
