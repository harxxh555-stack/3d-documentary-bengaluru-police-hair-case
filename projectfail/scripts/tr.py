import soundfile as sf, sys
from faster_whisper import WhisperModel
F_=sys.argv[1]; A=sf.read(F_,dtype='float32')[0]; n=len(A)/16000
m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=4)
P="Pahaad par brake fail, handbrake kheencha, normal gaadi ghoom gayi, teen crore ki Maybach seedhi ruk gayi, pichhle pahiye, jaam, control se bahar, button, dabaye rakho, computer chaaron pahiye rokta hai, brake pump karo, baar baar, pressure wapas, gear neeche lao, engine khud speed girayega, dheere dheere, engine band mat karna, steering bhaari, sach batao, yes ya no, save kar lo, ek din"
t=0
while t<n:
    seg,_=m.transcribe(A[int(t*16000):int(min(n,t+9)*16000)],language='hi',word_timestamps=True,beam_size=2,condition_on_previous_text=False,initial_prompt=P)
    print('%.1f'%t,' '.join('%s@%.2f'%(w.word.strip(),t+w.start) for s in seg for w in s.words),flush=True); t+=9
