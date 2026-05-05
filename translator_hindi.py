"""
Hindi Translation Module
Handles translation of notes to Hindi
"""

from googletrans import Translator
import time

class HindiTranslator:
    def __init__(self):
        self.translator = Translator()
    
    def translate_text(self, text, max_retries=3):
        """Translate English text to Hindi"""
        if not text or len(text.strip()) == 0:
            return ""
        
        for attempt in range(max_retries):
            try:
                translation = self.translator.translate(text, dest='hi')
                return translation.text
            except Exception as e:
                print(f"Translation attempt {attempt + 1} failed: {str(e)}")
                time.sleep(1)
        
        return text  # Return original if translation fails
    
    def translate_notes(self, notes_dict):
        """Translate complete notes dictionary to Hindi"""
        hindi_notes = {}
        
        # Translate title
        hindi_notes["title"] = self.translate_text(notes_dict["title"])
        
        # Translate summary
        hindi_notes["summary"] = self.translate_text(notes_dict["summary"])
        
        # Translate key points
        hindi_notes["key_points"] = []
        for point in notes_dict["key_points"]:
            hindi_notes["key_points"].append(self.translate_text(point))
        
        # Translate important terms
        hindi_notes["important_terms"] = []
        for term in notes_dict["important_terms"]:
            hindi_notes["important_terms"].append(self.translate_text(term))
        
        # Translate detailed notes sections
        hindi_notes["detailed_notes"] = []
        for section in notes_dict["detailed_notes"]:
            translated_section = {
                "title": self.translate_text(section["title"]),
                "content": []
            }
            for content in section["content"]:
                translated_section["content"].append(self.translate_text(content))
            hindi_notes["detailed_notes"].append(translated_section)
        
        # Copy statistics (numbers don't need translation)
        hindi_notes["statistics"] = notes_dict["statistics"]
        
        # Translate full transcript (optional - might be long)
        if len(notes_dict["full_transcript"]) < 5000:  # Only if not too long
            hindi_notes["full_transcript"] = self.translate_text(notes_dict["full_transcript"])
        else:
            hindi_notes["full_transcript"] = "Transcript too long for translation"
        
        return hindi_notes
    
    def format_hindi_notes(self, hindi_notes):
        """Format Hindi notes for display"""
        formatted = f"""
# {hindi_notes['title']}

## 📊 आंकड़े (Statistics)
- कुल शब्द: {hindi_notes['statistics']['total_words']}
- मुख्य बिंदु: {len(hindi_notes['key_points'])}
- महत्वपूर्ण शब्द: {len(hindi_notes['important_terms'])}

## 📝 सारांश (Summary)
{hindi_notes['summary']}

## ⭐ मुख्य बिंदु (Key Points)
"""
        for i, point in enumerate(hindi_notes['key_points'], 1):
            formatted += f"\n{i}. {point}"
        
        formatted += "\n\n## 📚 महत्वपूर्ण शब्द (Important Terms)\n"
        formatted += ", ".join(hindi_notes['important_terms'])
        
        formatted += "\n\n## 📖 विस्तृत नोट्स (Detailed Notes)\n"
        for section in hindi_notes['detailed_notes']:
            formatted += f"\n### {section['title']}\n"
            for content in section['content']:
                formatted += f"• {content}\n"
        
        return formatted