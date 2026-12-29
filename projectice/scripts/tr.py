import soundfile as sf, sys
from faster_whisper import WhisperModel
A=sf.read('/home/user/projectice/audio/vo16.wav',dtype='float32')[0]
m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=2)
P=((0,15,'बर्फ पर ब्रेक मारा और गाड़ी रुकी ही नहीं ब्रेक फेल नहीं ब्रेक बिल्कुल ठीक था रोड पर थी ब्लैक आइस'),(14,29,'बर्फ पर गाड़ी रुकने में दस गुना तक ज़्यादा दूरी ले सकती है घबरा के ज़ोर से ब्रेक मारा स्टीयरिंग घुमाया और गाड़ी घूम गई'),(28,43.07,'एक्सेलेरेटर छोड़ो झटके से ब्रेक मत मारो स्टीयरिंग उधर जहाँ जाना है तीन करोड़ की मेबैक न्यू ईयर पर पहाड़ यस या नो'))
P=P+((26.9,37.6,'फिसले तो याद रखना एक्सेलेरेटर छोड़ो झटके से ब्रेक मत मारो और स्टीयरिंग उधर जहाँ जाना है तीन करोड़ की मेबैक भी बर्फ पर खिलौना है'),(14.6,19.2,'ड्राइवर को लगता है रोड बस गीली है और टायर की पकड़ गायब'),(33.9,43.07,'तीन करोड़ की मेबैक भी बर्फ पर खिलौना है न्यू ईयर पर पहाड़ जा रहे हो यस या नो'))
P=P[int(sys.argv[1])]; a,b,p=P
seg,_=m.transcribe(A[int(a*16000):int(b*16000)],language='hi',word_timestamps=True,beam_size=2,condition_on_previous_text=False,initial_prompt=p,temperature=0)
print(a,' '.join('%s@%.2f'%(w.word.strip(),a+w.start) for s in seg for w in s.words),flush=True)
