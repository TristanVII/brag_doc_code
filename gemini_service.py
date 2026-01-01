from google import genai
import logging
from typing import Optional
import config

logger = logging.getLogger(__name__)


class GeminiService:
    """Service for AI-powered text processing using Google Gemini."""
    
    def __init__(self):
        self.client = genai.Client(api_key=config.GEMINI_API_KEY)
        self.model_name = 'gemini-2.5-flash-lite'
    
    def format_daily_entry(self, raw_text: str) -> str:
        """
        Clean up and format a daily brag document entry.
        Ensures proper grammar, clarity, and professional tone.
        
        Args:
            raw_text: The user's raw response
            
        Returns:
            str: Formatted and polished text
        """
        try:
            prompt = f"""You are helping format daily accomplishment entries for a professional brag document.

The user provided this response:
---
{raw_text}
---

Please improve this entry by:
1. Fixing any grammar, spelling, or punctuation errors
2. Making it clear and concise
3. Maintaining a professional but authentic tone
4. Keeping the original meaning and content
5. Using bullet points if multiple items are mentioned

Return ONLY the improved text, without any additional commentary or labels."""

            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt
            )
            formatted_text = response.text.strip()
            
            logger.info("Successfully formatted daily entry")
            return formatted_text
            
        except Exception as e:
            logger.error(f"Failed to format daily entry: {e}")
            # Return original text if AI processing fails
            return raw_text
    
    def generate_monthly_summary(self, daily_entries: list, monthly_reflection: Optional[dict] = None) -> str:
        """
        Generate a comprehensive monthly summary from daily entries and monthly reflection.
        
        Args:
            daily_entries: List of daily entry dictionaries
            monthly_reflection: Optional monthly reflection dictionary
            
        Returns:
            str: Markdown-formatted monthly summary
        """
        try:
            # Prepare daily entries text
            daily_text = "\n\n".join([
                f"**{entry.get('date')}**\n{entry.get('response', '')}"
                for entry in daily_entries
            ])
            
            # Prepare monthly reflection if available
            reflection_text = ""
            if monthly_reflection:
                reflection_text = f"\n\n## Monthly Reflection\n{monthly_reflection.get('response', '')}"
            
            # Get month and year for the summary
            if daily_entries:
                first_entry_date = daily_entries[0].get('date', '2026-01-01')
                month_year = first_entry_date[:7]  # YYYY-MM
            else:
                month_year = "Unknown"
            
            prompt = f"""You are creating a professional monthly summary for a brag document. This document will be used for performance reviews, career reflection, and tracking professional growth.

# Daily Entries for {month_year}
{daily_text}
{reflection_text}

Please create a comprehensive monthly summary with the following structure:

# Monthly Summary: [Month Year]

## 🎯 Key Achievements
[List 3-7 major accomplishments with specific outcomes/impact]

## 📊 Projects & Deliverables
[Summarize projects completed or progressed, with context]

## 🌱 Skills & Growth
[Highlight new skills learned or existing skills improved]

## 🤝 Collaboration & Impact
[Describe teamwork, mentoring, or leadership activities]

## 💡 Challenges Overcome
[Note significant problems solved or obstacles navigated]

## 📈 Metrics & Outcomes
[Include any quantifiable results or measurable impact]

## 🔮 Looking Ahead
[Based on the entries, what themes or focus areas are emerging?]

---

Guidelines:
- Be specific and use concrete examples from the entries
- Highlight achievements and impact, not just activities
- Use professional language suitable for performance reviews
- Include metrics and outcomes where mentioned
- Group similar activities together
- Focus on what matters most professionally
- Keep bullet points concise but meaningful

Return ONLY the markdown-formatted summary."""

            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt
            )
            summary = response.text.strip()
            
            logger.info(f"Successfully generated monthly summary for {month_year}")
            return summary
            
        except Exception as e:
            logger.error(f"Failed to generate monthly summary: {e}")
            return f"# Monthly Summary\n\nError generating summary: {str(e)}\n\nPlease review raw entries."
    
    def format_monthly_reflection(self, raw_text: str) -> str:
        """
        Format and improve a monthly reflection response.
        
        Args:
            raw_text: The user's raw monthly reflection
            
        Returns:
            str: Formatted reflection text
        """
        try:
            prompt = f"""You are helping format a monthly reflection for a professional brag document.

The user provided this monthly reflection:
---
{raw_text}
---

Please improve this reflection by:
1. Fixing grammar, spelling, and punctuation
2. Organizing thoughts clearly (use sections/bullets if helpful)
3. Maintaining a professional tone while keeping authenticity
4. Keeping all the original content and meaning
5. Making it suitable for a professional brag document

Return ONLY the improved text in markdown format."""

            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt
            )
            formatted_text = response.text.strip()
            
            logger.info("Successfully formatted monthly reflection")
            return formatted_text
            
        except Exception as e:
            logger.error(f"Failed to format monthly reflection: {e}")
            return raw_text
