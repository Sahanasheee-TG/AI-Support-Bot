from flask import Blueprint, request, jsonify
import speech_recognition as sr
import io
import tempfile
import os
from pydub import AudioSegment
from pydub.exceptions import CouldntDecodeError

voice_bp = Blueprint('voice', __name__)

@voice_bp.route('/speech-to-text', methods=['POST'])
def speech_to_text():
    temp_input_file = None
    temp_wav_file = None
    
    try:
        if 'audio' not in request.files:
            return jsonify({'success': False, 'error': 'No audio file provided'})
        
        audio_file = request.files['audio']
        
        # Get file extension from content type or filename
        content_type = audio_file.content_type or ''
        filename = audio_file.filename or ''
        
        # Determine file extension
        if 'webm' in content_type or filename.endswith('.webm'):
            ext = '.webm'
        elif 'mp4' in content_type or filename.endswith('.mp4'):
            ext = '.mp4'
        elif 'ogg' in content_type or filename.endswith('.ogg'):
            ext = '.ogg'
        elif 'wav' in content_type or filename.endswith('.wav'):
            ext = '.wav'
        else:
            ext = '.webm'  # Default for most browsers
        
        # Save original audio file
        with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as temp_input:
            temp_input_file = temp_input.name
            audio_file.save(temp_input_file)
        
        # Convert to WAV if needed
        if ext != '.wav':
            try:
                audio_segment = AudioSegment.from_file(temp_input_file)
                # Convert to WAV with proper settings for speech recognition
                audio_segment = audio_segment.set_frame_rate(16000).set_channels(1)
                
                with tempfile.NamedTemporaryFile(delete=False, suffix='.wav') as temp_wav:
                    temp_wav_file = temp_wav.name
                    audio_segment.export(temp_wav_file, format='wav')
                    
            except CouldntDecodeError:
                return jsonify({'success': False, 'error': 'Unsupported audio format'})
        else:
            temp_wav_file = temp_input_file
        
        # Initialize recognizer
        r = sr.Recognizer()
        
        # Convert speech to text
        with sr.AudioFile(temp_wav_file) as source:
            # Adjust for ambient noise
            r.adjust_for_ambient_noise(source, duration=0.5)
            audio = r.record(source)
            text = r.recognize_google(audio)
        
        return jsonify({'success': True, 'text': text})
        
    except sr.UnknownValueError:
        return jsonify({'success': False, 'error': 'Could not understand audio'})
    except sr.RequestError as e:
        return jsonify({'success': False, 'error': f'Speech recognition error: {str(e)}'})
    except Exception as e:
        return jsonify({'success': False, 'error': f'Voice recognition failed: {str(e)}'})
    
    finally:
        # Clean up temporary files
        if temp_input_file and os.path.exists(temp_input_file):
            try:
                os.unlink(temp_input_file)
            except:
                pass
        if temp_wav_file and temp_wav_file != temp_input_file and os.path.exists(temp_wav_file):
            try:
                os.unlink(temp_wav_file)
            except:
                pass