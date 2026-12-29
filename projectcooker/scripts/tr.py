import soundfile as sf, sys
from faster_whisper import WhisperModel
A=sf.read('/home/user/projectcooker/audio/vo16.wav',dtype='float32')[0]
m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=2)
P=((0,17,'कुकर की सीटी नहीं बजी और पूरा किचन उड़ गया गलती कुकर की नहीं इस छोटे से छेद की थी अंदर पानी भाप बनता है और भाप ढक्कन को धकेलती है लगभग तीन सौ किलो के ज़ोर से सीटी का काम'),(13,31.7,'सीटी का काम एक्स्ट्रा भाप बाहर निकालना पर दाल का एक दाना फंस गया तो रास्ता बंद अब बचाता है सिर्फ ये सेफ्टी वाल्व और अगर वो भी खराब हो बूम इसलिए ढक्कन लगाने से पहले छेद चेक करो और ढक्कन कभी ज़बरदस्ती मत खोलो वरना अगली बार'))
a,b,p=P[int(sys.argv[1])]
seg,_=m.transcribe(A[int(a*16000):int(b*16000)],language='hi',word_timestamps=True,beam_size=2,condition_on_previous_text=False,initial_prompt=p,temperature=0)
print(a,' '.join('%s@%.2f-%.2f'%(w.word.strip(),a+w.start,a+w.end) for s in seg for w in s.words),flush=True)
