"""python tools/sheet.py k3 [kaç kare=9] [çıkış.jpg] [--film ad]   ÇİZİLMİŞ videodan (out/k3.mkv) eşit aralıklı kareler, üçlü sıralar
→ qa/sheet_k3.jpg.  tools/render.py'den sonra bakın: tek kareyi yeniden çizmez, gerçekten yazılmış videoyu gösterir."""
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ortam                                                    # noqa: E402
ortam.kur()

if len(sys.argv) < 2: sys.exit(__doc__)
s = sys.argv[1]; k = int(sys.argv[2]) if len(sys.argv) > 2 else 9; o = sys.argv[3] if len(sys.argv) > 3 else 'qa/sheet_%s.jpg' % s
if not os.path.exists('out/%s.mkv' % s): sys.exit('HATA: out/%s.mkv yok. Önce: python tools/render.py %s' % (s, s))
n = int(subprocess.run([ortam.arac('ffprobe'), '-v', 'error', '-count_packets', '-select_streams', 'v', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', 'out/%s.mkv' % s], capture_output=True, text=True).stdout.strip().strip(','))
st = max(1, (n + k - 1) // k); r = (k + 2) // 3
os.makedirs(os.path.dirname(os.path.abspath(o)), exist_ok=True)
subprocess.run([ortam.arac('ffmpeg'), '-v', 'error', '-y', '-i', 'out/%s.mkv' % s, '-vf', "select='not(mod(n\\,%d))',scale=640:-1,tile=3x%d,format=yuvj420p" % (st, r), '-frames:v', '1', '-q:v', '4', o], check=True)
print(os.path.abspath(o), n, 'kare, her', st, 'karede bir')
