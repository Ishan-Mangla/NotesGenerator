"""
Video Processing Module
Handles video downloading, transcription, and audio extraction
"""

import whisper
from pytube import YouTube
import os
import tempfile
import re
from youtube_transcript_api import YouTubeTranscriptApi

class VideoProcessor:
    def __init__(self):
        """Initialize the video processor with Whisper model"""
        print("Loading Whisper model... This may take a moment.")
        self.model = whisper.load_model("base")  # You can change to "small", "medium", "large" for better accuracy
        print("Model loaded successfully!")
    
    def extract_video_id(self, url):
        """Extract YouTube video ID from URL"""
        patterns = [
            r'(?:youtube\.com\/watch\?v=)([\w-]+)',
            r'(?:youtu\.be\/)([\w-]+)',
            r'(?:youtube\.com\/embed\/)([\w-]+)',
            r'(?:youtube\.com\/v\/)([\w-]+)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                return match.group(1)
        return None
    
    def get_youtube_transcript(self, url):
        """Fetch existing YouTube transcript if available"""
        try:
            video_id = self.extract_video_id(url)
            if video_id:
                transcript_list = YouTubeTranscriptApi.get_transcript(video_id)
                full_text = " ".join([entry['text'] for entry in transcript_list])
                return full_text
        except Exception as e:
            print(f"No existing transcript found: {str(e)}")
        return None
    
    def download_youtube_audio(self, url):
        """Download audio from YouTube video"""
        try:
            yt = YouTube(url)
            print(f"Downloading: {yt.title}")
            
            # Get audio stream
            audio_stream = yt.streams.filter(only_audio=True).first()
            
            # Create temporary file
            temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".mp4")
            audio_stream.download(filename=temp_file.name)
            
            return temp_file.name, yt.title
            
        except Exception as e:
            print(f"Error downloading video: {str(e)}")
            return None, None
    
    def transcribe_audio(self, audio_path):
        """Transcribe audio using Whisper"""
        try:
            print("Transcribing audio... This may take a few minutes.")
            result = self.model.transcribe(audio_path)
            return result["text"]
        except Exception as e:
            print(f"Transcription error: {str(e)}")
            return None
    
    def process_youtube_video(self, url):
        """Complete processing of YouTube video"""
        # First try to get existing transcript
        transcript = self.get_youtube_transcript(url)
        
        if transcript:
            print("Using existing YouTube transcript")
            return transcript, None
        
        # If no transcript, download and transcribe
        audio_path, title = self.download_youtube_audio(url)
        if audio_path:
            transcript = self.transcribe_audio(audio_path)
            # Clean up temp file
            os.unlink(audio_path)
            return transcript, title
        
        return None, None
    
    def process_local_video(self, video_path):
        """Process locally uploaded video file"""
        return self.transcribe_audio(video_path)