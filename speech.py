import streamlit as st
try:
    import speech_recognition as sr
except ImportError:
    sr = None

class SpeechModule:
    def capture_audio(self):
        if hasattr(st, "audio_input"):
            return st.audio_input("🎤 Speak your request")
        return None
    def transcribe(self, audio_bytes):
        if not audio_bytes:
            return None
        if sr is None:
            st.warning("⚠️ `speech_recognition` library not installed. Run `pip install SpeechRecognition`.")
            return None
        r = sr.Recognizer()
        try:
            with sr.AudioFile(audio_bytes) as source:
                audio_data = r.record(source)
                text = r.recognize_google(audio_data)
                return text
        except Exception as e:
            if sr:
                if isinstance(e, sr.UnknownValueError):
                    st.warning("Could not understand audio. Please speak clearly.")
                    return None
                if isinstance(e, sr.RequestError):
                    st.warning(f"Speech service error: {e}")
                    return None
            st.warning(f"Error transcribing: {e}")
            return None