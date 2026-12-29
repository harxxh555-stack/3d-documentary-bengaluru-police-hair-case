"""Generate narration per scene with Kokoro (hm_omega, Apache-2.0 open weights). Writes audio/vo/vo_<sc>.wav + durations.json"""
import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
R = '/home/user/project'
k = Kokoro(R + '/assets/tts/kokoro-v1.0.onnx', R + '/assets/tts/voices-v1.0.bin')
LINES = {
 's01': ["बेंगलुरु में जिस पुलिसवाले ने बीच सड़क पर एक लड़की को बाल पकड़कर झटका था...",
         "उस केस में सिर्फ़ तीन दिनों के अंदर पूरा गेम ही पलट गया।"],
 's02': ["देखो, यह है बेंगलुरु का कोटक महिंद्रा बैंक...", "जहाँ तीन दिसंबर को आती है यह लड़की, सोनू शेट्टी।"],
 's03': ["साइबर क्राइम अलर्ट की वजह से सोनू शेट्टी का अकाउंट फ्रीज़ था।", "यानी, वह अपना ही पैसा नहीं निकाल सकती थी।"],
 's04': ["बैंक के मुताबिक़, स्टाफ़ ने सिर्फ़ दस मिनट इंतज़ार करने को कहा।", "लेकिन इतने में ही सोनू शेट्टी स्टाफ़ पर चिल्लाने लगती है।"],
 's05': ["बैंक का आरोप है कि उसने पत्थर मारकर बैंक का डिजिटल बोर्ड तोड़ दिया...", "जो बैंक के हिसाब से बारह लाख रुपये का था।"],
 's06': ["रिपोर्ट्स के मुताबिक़, स्टाफ़ एक सौ बारह पर कॉल करके पुलिस बुला लेता है।", "और तभी यहाँ पहुँचते हैं ए एस आई नारायणप्पा।"],
 's07': ["पुलिस के मुताबिक़, सोनू शेट्टी नारायणप्पा को गाली देती है, और उनके हाथ पर दाँत गड़ा देती है।",
         "नारायणप्पा अपने साथी से लेडी पुलिस बुलाने को कहते हैं...",
         "लेकिन लेडी पुलिस के आने से पहले ही, गुस्से में वह सोनू शेट्टी के बाल पकड़कर उसे झटक देते हैं।"],
 's08': ["इस सीन का वीडियो वायरल हो जाता है...", "और नारायणप्पा उसी दिन सस्पेंड हो जाते हैं।"],
 's09': ["लेकिन कहानी यहाँ ख़त्म नहीं होती।", "अपने ऊपर दो एफ़ आई आर होते ही, रिपोर्ट्स के मुताबिक़, सोनू शेट्टी का फ़ोन बंद आने लगता है।"],
 's10': ["पाँच दिसंबर को पुलिस सोनू शेट्टी को ढूँढकर पकड़ लेती है।"],
 's11': ["और कोर्ट उसे चौदह दिन की ज्यूडिशियल कस्टडी में भेज देता है।"],
 's12': ["और जिस नारायणप्पा को सस्पेंड किया गया था...", "रिपोर्ट्स के मुताबिक़, शुरुआती जाँच के बाद वह वापस ड्यूटी पर आ चुके हैं।"],
}
out = {}
for sc, lines in LINES.items():
    parts, spans, t = [], [], 0.0
    for i, ln in enumerate(lines):
        a, sr = k.create(ln, voice='hm_omega', speed=1.3, lang='hi')
        a = np.asarray(a, dtype=np.float32)
        # trim leading/trailing silence
        idx = np.where(np.abs(a) > 0.01)[0]
        a = a[max(0, idx[0] - 600): idx[-1] + 1200]
        spans.append((round(t, 3), round(t + len(a) / sr, 3)))
        parts.append(a); t += len(a) / sr
        if i < len(lines) - 1:
            gap = 0.22; parts.append(np.zeros(int(gap * sr), np.float32)); t += gap
    y = np.concatenate(parts)
    y = y / max(1e-6, np.abs(y).max()) * 0.89
    sf.write(f'{R}/audio/vo/vo_{sc}.wav', y, sr)
    out[sc] = dict(dur=round(len(y) / sr, 3), spans=spans, lines=lines)
    print(sc, out[sc]['dur'])
json.dump(out, open(f'{R}/audio/vo/vo.json', 'w'), ensure_ascii=False, indent=1)
print('total', sum(v['dur'] for v in out.values()))
