import sys, json
from faster_whisper import WhisperModel
m = WhisperModel(sys.argv[2] if len(sys.argv)>2 else "small", device="cpu", compute_type="int8")
import subprocess, numpy as np
raw=subprocess.run(["ffmpeg","-v","error","-i",sys.argv[1],"-ac","1","-ar","16000","-f","f32le","-"],capture_output=True).stdout
aud=np.frombuffer(raw,np.float32)
segs, _ = m.transcribe(aud, language="tr", word_timestamps=True, vad_filter=False)
words=[]
for s in segs:
    for w in s.words: words.append((round(w.start,2), round(w.end,2), w.word.strip()))
for w in words: print(w)
json.dump(words, open(sys.argv[1]+".words.json","w",encoding="utf-8"), ensure_ascii=False)
