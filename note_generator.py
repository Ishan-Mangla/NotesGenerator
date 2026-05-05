"""
Notes Generation Module
Converts transcript into structured, easy-to-read notes
"""

import re
from collections import Counter

class NoteGenerator:
    def __init__(self):
        self.stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'so', 'for', 'of', 'to', 
                          'in', 'on', 'at', 'by', 'with', 'without', 'is', 'are', 'was', 
                          'were', 'be', 'been', 'being', 'have', 'has', 'had', 'having'}
    
    def generate_notes(self, transcript, title="Video Lecture"):
        """Generate comprehensive notes from transcript"""
        
        # Clean the transcript
        transcript = self._clean_text(transcript)
        
        # Split into sentences
        sentences = self._split_sentences(transcript)
        
        # Create structured notes
        notes = {
            "title": title,
            "summary": self._generate_summary(sentences),
            "key_points": self._extract_key_points(sentences),
            "detailed_notes": self._create_detailed_notes(sentences),
            "important_terms": self._extract_important_terms(transcript, sentences),
            "statistics": self._get_statistics(sentences, transcript),
            "full_transcript": transcript
        }
        
        return notes
    
    def _clean_text(self, text):
        """Clean and normalize text"""
        # Remove extra spaces
        text = re.sub(r'\s+', ' ', text)
        # Remove special characters but keep punctuation
        text = re.sub(r'[^\w\s\.\!\?\,]', '', text)
        return text.strip()
    
    def _split_sentences(self, text):
        """Split text into sentences"""
        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip() for s in sentences if len(s.strip()) > 10]
        return sentences
    
    def _generate_summary(self, sentences, num_sentences=5):
        """Generate summary from first few sentences"""
        if len(sentences) < num_sentences:
            return " ".join(sentences)
        
        # Take first few sentences as summary
        summary_sentences = sentences[:num_sentences]
        summary = " ".join(summary_sentences)
        
        # Add introduction if needed
        intro = "This lecture covers important concepts and key insights. "
        
        return intro + summary
    
    def _extract_key_points(self, sentences):
        """Extract key points from transcript"""
        key_points = []
        
        # Keywords that indicate important points
        indicators = ['important', 'key', 'main', 'essential', 'critical', 'significant', 
                     'remember', 'note that', 'crucial', 'fundamental', 'principle']
        
        for sentence in sentences:
            sentence_lower = sentence.lower()
            # Check if sentence contains indicator words
            if any(indicator in sentence_lower for indicator in indicators):
                key_points.append(sentence)
            
            # Also capture longer sentences (likely detailed explanations)
            elif len(sentence.split()) > 15 and len(key_points) < 15:
                key_points.append(sentence)
        
        # If no key points found, take first 10 sentences
        if not key_points:
            key_points = sentences[:10]
        
        # Remove duplicates and limit to 15 points
        unique_points = []
        for point in key_points:
            if point not in unique_points:
                unique_points.append(point)
        
        return unique_points[:15]
    
    def _create_detailed_notes(self, sentences):
        """Create detailed section-wise notes"""
        sections = []
        
        # Group sentences into topics (every 3-5 sentences as a section)
        section_size = 5
        for i in range(0, min(len(sentences), 30), section_size):
            section_sentences = sentences[i:i+section_size]
            if section_sentences:
                # Create section title from first sentence keywords
                title_words = section_sentences[0].split()[:5]
                section_title = " ".join(title_words) + "..."
                
                sections.append({
                    "title": f"Topic {len(sections)+1}: {section_title}",
                    "content": section_sentences
                })
        
        return sections
    
    def _extract_important_terms(self, transcript, sentences):
        """Extract important technical terms"""
        # Split into words
        words = transcript.split()
        
        # Count word frequency
        word_freq = Counter(words)
        
        # Filter important words (capitalized, long words, or frequent)
        important_terms = []
        
        for word, freq in word_freq.most_common(30):
            word_clean = word.strip('.,!?;:')
            
            # Criteria for important terms
            if (len(word_clean) > 6 and freq > 2) or \
               (word_clean[0].isupper() and len(word_clean) > 3) or \
               (word_clean.isupper() and len(word_clean) > 2) or \
               (freq > 5 and len(word_clean) > 4):
                
                if word_clean.lower() not in self.stop_words and word_clean not in important_terms:
                    important_terms.append(word_clean)
        
        # Also check for repeated phrases in sentences
        for sentence in sentences[:20]:
            if len(sentence.split()) > 3:
                # Check for quoted terms
                quoted = re.findall(r'"([^"]*)"', sentence)
                important_terms.extend(quoted)
        
        # Remove duplicates and limit
        important_terms = list(dict.fromkeys(important_terms))
        return important_terms[:20]
    
    def _get_statistics(self, sentences, transcript):
        """Get video statistics"""
        word_count = len(transcript.split())
        sentence_count = len(sentences)
        avg_sentence_length = word_count / sentence_count if sentence_count > 0 else 0
        
        return {
            "total_words": word_count,
            "total_sentences": sentence_count,
            "average_sentence_length": round(avg_sentence_length, 1),
            "estimated_duration_minutes": round(word_count / 130, 1)  # Avg speaking rate
        }
    
    def format_notes_for_display(self, notes):
        """Format notes nicely for display"""
        formatted = f"""
# {notes['title']}

## 📊 Statistics
- Total words: {notes['statistics']['total_words']}
- Key points extracted: {len(notes['key_points'])}
- Important terms: {len(notes['important_terms'])}

## 📝 Summary
{notes['summary']}

## ⭐ Key Points
"""
        for i, point in enumerate(notes['key_points'], 1):
            formatted += f"\n{i}. {point}"
        
        formatted += "\n\n## 📚 Important Terms\n"
        formatted += ", ".join(notes['important_terms'])
        
        formatted += "\n\n## 📖 Detailed Notes\n"
        for section in notes['detailed_notes']:
            formatted += f"\n### {section['title']}\n"
            for content in section['content']:
                formatted += f"• {content}\n"
        
        return formatted