import soundfile as sf, sys, numpy as np
from faster_whisper import WhisperModel
A=sf.read('/home/user/projectgas/audio/vo16.wav',dtype='float32')[0]
m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=2)
L=((0,3.35,'बस लाइट का स्विच दबाया और पूरा घर उड़ गया'),(3.45,6.9,'गलती स्विच की नहीं रात भर लीक होती गैस की थी'),(6.85,9.2,'सिलेंडर की गैस हवा से भारी होती है'),(9.15,11.1,'इसलिए फर्श पर जमती रहती है'),(11.3,13.35,'चुपचाप पूरे किचन में'),(13.35,16.8,'फिर स्विच के अंदर एक छोटी सी चिंगारी बूम'),
(16.8,19.1,'और वो बदबू गैस की अपनी नहीं है'),(18.7,22.1,'जानबूझकर मिलाई जाती है ताकि आप बच सको'),(22.0,25.6,'बदबू आए तो स्विच को हाथ मत लगाओ ना ऑन ना ऑफ'),(25.5,28.6,'रेगुलेटर बंद करो खिड़की खोलो और बाहर निकलो'),(28.6,29.9,'वरना अगली बार'))
for a,b,p in L[int(sys.argv[1])::2]:
    x=A[int(a*16000):int(b*16000)].copy(); x*=.5/max(.01,abs(x).max()); x=np.r_[np.zeros(4800,'f'),x,np.zeros(8000,'f')]
    seg,_=m.transcribe(x,language='hi',word_timestamps=True,beam_size=2,condition_on_previous_text=False,initial_prompt=p,temperature=0,max_new_tokens=60)
    print('%05.1f '%a+' '.join('%s@%.2f'%(w.word.strip(),a-.3+w.start) for s in seg for w in s.words),flush=True)
