import soundfile as sf, sys
from faster_whisper import WhisperModel
A=sf.read('/home/user/projectgeyser/audio/vo16.wav',dtype='float32')[0]
m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=2)
P=((0,14,'गीज़र ऑन छोड़ दिया और बाथरूम उड़ गया गीज़र पुराना था नहीं बस एक छोटा सा वाल्व जाम था थर्मोस्टेट खराब हुआ तो पानी गर्म होता गया'),(12,27,'सौ डिग्री से भी ऊपर फिर भी उबला नहीं क्योंकि बंद टैंक का प्रेशर उसे रोक रहा था ये प्रेशर सेफ्टी वाल्व निकालता है पर वो तो जाम था टैंक फटा और पानी एक पल में भाप'),(25,39.4,'भाप सत्रह सौ गुना तक फैल सकती है याद रखना वाल्व से पानी टपके तो उसे बंद मत करना गीज़र ऑफ करो और मैकेनिक बुलाओ तुम्हारा गीज़र अभी ऑन है यस या नो जाके देखो कहीं तुमने भी'))
a,b,p=P[int(sys.argv[1])]
seg,_=m.transcribe(A[int(a*16000):int(b*16000)],language='hi',word_timestamps=True,beam_size=2,condition_on_previous_text=False,initial_prompt=p,temperature=0)
print(a,' '.join('%s@%.2f'%(w.word.strip(),a+w.start) for s in seg for w in s.words),flush=True)
