"""Join screenshots: sheet.py out.png cols a.png b.png ..."""
import sys
from PIL import Image
I=[Image.open(p).convert('RGB') for p in sys.argv[3:]]; c=int(sys.argv[2]); w,h=I[0].size
o=Image.new('RGB',(c*(w+8),((len(I)+c-1)//c)*(h+8)),(90,0,90))
for i,m in enumerate(I): o.paste(m,((i%c)*(w+8),(i//c)*(h+8)))
o.save(sys.argv[1])
