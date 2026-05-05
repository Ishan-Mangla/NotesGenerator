"""
Main Streamlit Application
Complete Video to Notes Generator with UI
"""

import streamlit as st
from video_processor import VideoProcessor
from note_generator import NoteGenerator
from translator_hindi import HindiTranslator
import os
import tempfile

# Page configuration
st.set_page_config(
    page_title="Video to Notes Generator",
    page_icon="📝",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better UI
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .info-box {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
    }
    .success-box {
        background-color: #d4edda;
        color: #155724;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# Initialize processors
@st.cache_resource
def init_processors():
    return {
        'video': VideoProcessor(),
        'notes': NoteGenerator(),
        'translator': HindiTranslator()
    }

def main():
    # Header
    st.markdown('<p class="main-header">🎥 Video to Complete Notes Generator</p>', unsafe_allow_html=True)
    st.markdown("Convert any video lecture into comprehensive notes in **English** and **Hindi**")
    st.markdown("---")
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ How to Use")
        st.markdown("""
        1. **Choose input type** (YouTube or local file)
        2. **Paste URL or upload video**
        3. **Wait for processing** (1-3 minutes)
        4. **View notes** in English/Hindi
        5. **Download** as text file
        
        ### Supported Formats
        - YouTube Videos
        - MP4, AVI, MOV
        - MP3, WAV
        
        ### Features
        ✅ Automatic transcription
        ✅ Key points extraction  
        ✅ Hindi translation
        ✅ Structured notes
        """)
        
        st.markdown("---")
        st.info("💡 **Tip**: Videos with clear audio work best!")
    
    # Main content
    processors = init_processors()
    
    # Input selection
    input_type = st.radio(
        "Select input source:",
        ["📺 YouTube URL", "📁 Upload Video File"],
        horizontal=True
    )
    
    video_path = None
    video_title = "Video Lecture"
    
    if input_type == "📺 YouTube URL":
        youtube_url = st.text_input(
            "Enter YouTube URL:",
            placeholder="https://www.youtube.com/watch?v=..."
        )
        
        if youtube_url:
            with st.spinner("📥 Processing YouTube video..."):
                transcript, title = processors['video'].process_youtube_video(youtube_url)
                if title:
                    video_title = title
                if transcript:
                    st.session_state['transcript'] = transcript
                    st.session_state['video_title'] = video_title
                    st.success(f"✅ Successfully processed: {video_title}")
                else:
                    st.error("Failed to process video. Please check the URL and try again.")
    
    else:  # Upload file
        uploaded_file = st.file_uploader(
            "Choose a video or audio file",
            type=['mp4', 'avi', 'mov', 'mkv', 'mp3', 'wav', 'm4a']
        )
        
        if uploaded_file:
            # Save uploaded file temporarily
            with tempfile.NamedTemporaryFile(delete=False, suffix=f".{uploaded_file.name.split('.')[-1]}") as tmp_file:
                tmp_file.write(uploaded_file.read())
                video_path = tmp_file.name
                video_title = uploaded_file.name
            
            with st.spinner("🎙️ Transcribing video... This may take a few minutes."):
                transcript = processors['video'].process_local_video(video_path)
                if transcript:
                    st.session_state['transcript'] = transcript
                    st.session_state['video_title'] = video_title
                    st.success(f"✅ Successfully transcribed: {video_title}")
                else:
                    st.error("Failed to transcribe video. Please try a different file.")
            
            # Cleanup
            if video_path and os.path.exists(video_path):
                os.unlink(video_path)
    
    # Generate notes if transcript is available
    if 'transcript' in st.session_state:
        st.markdown("---")
        
        # Generate notes
        with st.spinner("📝 Generating structured notes..."):
            notes = processors['notes'].generate_notes(
                st.session_state['transcript'],
                st.session_state['video_title']
            )
        
        # Language selection
        language = st.radio(
            "Select language for notes:",
            ["English", "हिंदी (Hindi)", "Both (English & Hindi)"],
            horizontal=True
        )
        
        # Display notes
        if language in ["English", "Both (English & Hindi)"]:
            st.subheader("📚 English Notes")
            
            # Statistics
            with st.expander("📊 Video Statistics", expanded=True):
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("Total Words", notes['statistics']['total_words'])
                with col2:
                    st.metric("Key Points", len(notes['key_points']))
                with col3:
                    st.metric("Important Terms", len(notes['important_terms']))
                with col4:
                    st.metric("Est. Duration", f"{notes['statistics']['estimated_duration_minutes']} min")
            
            # Summary
            with st.expander("📝 Summary", expanded=True):
                st.write(notes['summary'])
            
            # Key Points
            with st.expander("⭐ Key Points", expanded=True):
                for i, point in enumerate(notes['key_points'], 1):
                    st.markdown(f"**{i}.** {point}")
            
            # Important Terms
            with st.expander("📚 Important Terms", expanded=True):
                cols = st.columns(3)
                for i, term in enumerate(notes['important_terms']):
                    cols[i % 3].markdown(f"• {term}")
            
            # Detailed Notes
            with st.expander("📖 Detailed Notes", expanded=False):
                for section in notes['detailed_notes']:
                    st.markdown(f"### {section['title']}")
                    for content in section['content']:
                        st.markdown(f"• {content}")
                    st.markdown("---")
            
            # Full Transcript
            with st.expander("📄 Full Transcript", expanded=False):
                st.text_area("Complete transcript:", notes['full_transcript'], height=300)
        
        # Hindi Notes
        if language in ["हिंदी (Hindi)", "Both (English & Hindi)"]:
            with st.spinner("🔄 Translating to Hindi..."):
                hindi_notes = processors['translator'].translate_notes(notes)
            
            st.subheader("🇮🇳 हिंदी नोट्स (Hindi Notes)")
            
            with st.expander("📝 सारांश (Summary)", expanded=True):
                st.write(hindi_notes['summary'])
            
            with st.expander("⭐ मुख्य बिंदु (Key Points)", expanded=True):
                for i, point in enumerate(hindi_notes['key_points'], 1):
                    st.markdown(f"**{i}.** {point}")
            
            with st.expander("📚 महत्वपूर्ण शब्द (Important Terms)", expanded=True):
                cols = st.columns(3)
                for i, term in enumerate(hindi_notes['important_terms']):
                    cols[i % 3].markdown(f"• {term}")
            
            with st.expander("📖 विस्तृत नोट्स (Detailed Notes)", expanded=False):
                for section in hindi_notes['detailed_notes']:
                    st.markdown(f"### {section['title']}")
                    for content in section['content']:
                        st.markdown(f"• {content}")
                    st.markdown("---")
        
        # Export options
        st.markdown("---")
        st.subheader("💾 Export Notes")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("📋 Copy English Notes", use_container_width=True):
                english_text = processors['notes'].format_notes_for_display(notes)
                st.code(english_text, language="markdown")
                st.success("Copied to clipboard!")

        with col2:
            if st.button("🇮🇳 Copy Hindi Notes", use_container_width=True):
                if 'hindi_notes' in locals():
                    hindi_text = processors['translator'].format_hindi_notes(hindi_notes)
                    st.code(hindi_text, language="markdown")
                    st.success("Copied to clipboard!")
                else:
                    st.warning("Please select Hindi or Both option first")
        
        with col3:
            if st.button("📥 Download as TXT", use_container_width=True):
                # Create downloadable text file
                english_text = processors['notes'].format_notes_for_display(notes)
                if language in ["हिंदी (Hindi)", "Both (English & Hindi)"]:
                    hindi_text = processors['translator'].format_hindi_notes(hindi_notes)
                    full_text = f"{english_text}\n\n{'='*50}\n\nHINDI TRANSLATION\n{'='*50}\n\n{hindi_text}"
                else:
                    full_text = english_text
                
                st.download_button(
                    label="📥 Download Notes",
                    data=full_text,
                    file_name=f"{video_title}_notes.txt",
                    mime="text/plain",
                    use_container_width=True
                )

if __name__ == "__main__":
    main()