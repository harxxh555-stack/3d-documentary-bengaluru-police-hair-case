import soundfile as sf, sys, numpy as np
from faster_whisper import WhisperModel
A=sf.read('/home/user/projectcooker/audio/vo16.wav',dtype='float32')[0]
m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=2)
L=((0,3.35,'कुकर की सीटी नहीं बजी और पूरा किचन उड़ गया'),(3.45,7.0,'गलती कुकर की नहीं इस छोटे से छेद की थी'),(7.2,9.0,'अंदर पानी भाप बनता है'),(9.05,11.1,'और भाप ढक्कन को धकेलती है'),(11.1,13.5,'लगभग तीन सौ किलो के ज़ोर से'),(13.6,16.5,'सीटी का काम एक्स्ट्रा भाप बाहर निकालना'),
(16.55,19.9,'पर दाल का एक दाना फंस गया तो रास्ता बंद'),(19.9,22.3,'अब बचाता है सिर्फ ये सेफ्टी वाल्व'),(22.4,24.1,'और अगर वो भी खराब हो'),(24.1,27.7,'बूम इसलिए ढक्कन लगाने से पहले छेद चेक करो'),(27.7,30.1,'और ढक्कन कभी ज़बरदस्ती मत खोलो'),(30.15,31.6,'वरना अगली बार'))
for a,b,p in L[int(sys.argv[1])::2]:
    x=A[int(a*16000):int(b*16000)].copy(); x*=.5/max(.01,abs(x).max()); x=np.r_[np.zeros(4800,'f'),x,np.zeros(8000,'f')]
    seg,_=m.transcribe(x,language='hi',word_timestamps=True,beam_size=2,condition_on_previous_text=False,initial_prompt=p,temperature=0,max_new_tokens=60)
    print('%05.1f '%a+' '.join('%s@%.2f'%(w.word.strip(),a-.3+w.start) for s in seg for w in s.words),flush=True)
