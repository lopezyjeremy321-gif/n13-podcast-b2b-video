"""Transcribe un WAV con faster-whisper (modelo small, CPU, int8) y escribe las palabras con sus tiempos en JSON.
Uso: <python con faster-whisper> -I scripts/asr_palabras.py entrada.wav salida.json
Corre con el intérprete de pp05 (ya trae faster-whisper 1.2.1 y el modelo en la caché de Hugging Face); no modifica nada de pp05."""
import json
import subprocess
import sys
import time

import numpy as np
from faster_whisper import WhisperModel


def main(wav: str, out: str):
    t0 = time.perf_counter()
    model = WhisperModel("small", device="cpu", compute_type="int8")
    # El PyAV de ese entorno no acepta el argumento que usa decode_audio: se pasa el audio ya decodificado (16 kHz mono float32).
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", wav, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True, check=True).stdout
    audio = np.frombuffer(pcm, dtype=np.int16).astype(np.float32) / 32768.0
    segs, info = model.transcribe(audio, language="en", word_timestamps=True, beam_size=5, vad_filter=False)
    palabras = [{"w": w.word.strip(), "a": round(w.start, 3), "b": round(w.end, 3), "p": round(w.probability, 3)} for s in segs for w in (s.words or [])]
    json.dump({"modelo": "faster-whisper small int8 (CPU)", "segundos": round(time.perf_counter() - t0, 1), "duracion_audio": round(info.duration, 2), "palabras": palabras},
              open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=0)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
