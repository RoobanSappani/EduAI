import whisper
import soundfile as sf

def speech_to_text(file):

    model = whisper.load_model("small")
    audio_data, samplerate = sf.read(file)

    sf.write("temp.wav", audio_data, samplerate)
    result = model.transcribe("temp.wav")
    
    return result["text"]