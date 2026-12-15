from fontTools import subset
from fontTools.ttLib import TTFont
from pathlib import Path
import sys
target=Path('site/harbour.woff2')
chars=set('年月日時分秒萬米當前位置香港廣東道逆潮船票還點點出發手機銀行上車下車電腦一二三四五六七八九十請購買樓全部開啟閘口已付款地圖車費候船中環太平山國際金融中心行走碼頭深水埗天星金鐘尖沙咀西營盤錯誤確認輸入長度高度距離維多利亞港用戶模型建築面片材質水欄公里歌詞動作金額中央超過乘客搭乘電梯')
for name in sys.argv[1:]:chars.update(Path(name).read_text(encoding='utf-8'))
chars=''.join(sorted(c for c in chars if ord(c)>127))
font=TTFont('ref/NotoSansCJKhk-Bold.otf')
args=subset.Options()
args.layout_features=[]
args.name_IDs=[0,1,2,3,4,5,6,13,14]
cut=subset.Subsetter(options=args);cut.populate(text=chars);cut.subset(font)
for n in font['name'].names:
    if n.nameID in (1,3,4,6,16,17):
        n.string={1:'Harbour',3:'Harbour v1.0',4:'Harbour Bold',6:'Harbour-Bold',16:'Harbour',17:'Bold'}[n.nameID].encode(n.getEncoding())
font.flavor='woff2';font.save(target)
print('Subset written',len(chars),target.stat().st_size)
