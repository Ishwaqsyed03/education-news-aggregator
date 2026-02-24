"""
Speech-to-Text Service for Educational News Aggregator
Uses SpeechRecognition library for audio transcription
"""

import os
import tempfile
import speech_recognition as sr
from .nlp_service import categorize_text

# Supported audio formats
SUPPORTED_FORMATS = ['.wav', '.flac', '.aiff']


class SpeechService:
    """Speech-to-text service using SpeechRecognition"""
    
    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.supported_formats = SUPPORTED_FORMATS
    
    def transcribe_audio_file(self, audio_path):
        """
        Transcribe audio file to text
        
        Args:
            audio_path: Path to audio file (.wav, .flac, .aiff)
            
        Returns:
            Transcribed text as string
        """
        try:
            with sr.AudioFile(audio_path) as source:
                # Adjust for ambient noise
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                
                # Record the audio
                audio_data = self.recognizer.record(source)
                
                # Try offline recognition first (using Sphinx)
                try:
                    text = self.recognizer.recognize_sphinx(audio_data)
                    return text.strip() if text else "Could not transcribe audio."
                except sr.UnknownValueError:
                    return "Speech could not be understood."
                except sr.RequestError:
                    # Sphinx not available, try Google (requires internet)
                    try:
                        text = self.recognizer.recognize_google(audio_data)
                        return text.strip() if text else "Could not transcribe audio."
                    except sr.UnknownValueError:
                        return "Speech could not be understood."
                    except sr.RequestError as e:
                        raise SpeechError(f"Speech recognition service error: {e}")
                        
        except FileNotFoundError:
            raise SpeechError(f"Audio file not found: {audio_path}")
        except Exception as e:
            raise SpeechError(f"Failed to transcribe audio: {str(e)}")
    
    def transcribe_audio_bytes(self, audio_bytes, format_hint='.wav'):
        """
        Transcribe audio from bytes (for uploaded files)
        
        Args:
            audio_bytes: Audio file content as bytes
            format_hint: File extension hint for format
            
        Returns:
            Transcribed text as string
        """
        try:
            # Save to temporary file
            with tempfile.NamedTemporaryFile(suffix=format_hint, delete=False) as tmp:
                tmp.write(audio_bytes)
                tmp_path = tmp.name
            
            try:
                # Transcribe the temporary file
                result = self.transcribe_audio_file(tmp_path)
                return result
            finally:
                # Clean up temp file
                if os.path.exists(tmp_path):
                    os.unlink(tmp_path)
                    
        except Exception as e:
            raise SpeechError(f"Failed to transcribe audio: {str(e)}")
    
    def transcribe_and_categorize(self, audio_path=None, audio_bytes=None, format_hint='.wav'):
        """
        Transcribe audio and categorize the text
        
        Args:
            audio_path: Path to audio file (optional)
            audio_bytes: Audio bytes (optional)
            format_hint: File format hint for bytes
            
        Returns:
            dict with 'text' and 'category'
        """
        if audio_bytes:
            text = self.transcribe_audio_bytes(audio_bytes, format_hint)
        elif audio_path:
            text = self.transcribe_audio_file(audio_path)
        else:
            raise SpeechError("No audio provided")
        
        category = categorize_text(text) if text and not text.startswith("Speech could not") else "General"
        
        return {
            'text': text,
            'category': category
        }
    
    def is_valid_format(self, filename):
        """Check if file format is supported"""
        ext = os.path.splitext(filename)[1].lower()
        return ext in self.supported_formats
    
    def get_supported_formats(self):
        """Get list of supported audio formats"""
        return self.supported_formats.copy()
    
    def list_microphones(self):
        """List available microphones (for future live recording feature)"""
        try:
            return sr.Microphone.list_microphone_names()
        except Exception:
            return []


class SpeechError(Exception):
    """Custom exception for speech recognition errors"""
    pass


# Create singleton instance
_speech_service = None

def get_speech_service():
    """Get or create speech service singleton"""
    global _speech_service
    if _speech_service is None:
        _speech_service = SpeechService()
    return _speech_service


def transcribe_audio(audio_path=None, audio_bytes=None, format_hint='.wav'):
    """Convenience function to transcribe audio"""
    service = get_speech_service()
    if audio_bytes:
        return service.transcribe_audio_bytes(audio_bytes, format_hint)
    elif audio_path:
        return service.transcribe_audio_file(audio_path)
    raise SpeechError("No audio provided")


def transcribe_and_categorize(audio_path=None, audio_bytes=None, format_hint='.wav'):
    """Convenience function to transcribe and categorize"""
    service = get_speech_service()
    return service.transcribe_and_categorize(
        audio_path=audio_path, 
        audio_bytes=audio_bytes, 
        format_hint=format_hint
    )
