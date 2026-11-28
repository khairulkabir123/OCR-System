from PIL import Image,ImageDraw,ImageFont
p='test_input'; import os; os.makedirs(p,exist_ok=True)
img=Image.new('RGB',(1400,500),'white'); d=ImageDraw.Draw(img)
font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',48)
d.text((60,60),'OCR System Test Document',fill='black',font=font)
d.text((60,150),'Printed text: Invoice total is 1,250 BDT.',fill='black',font=font)
d.text((60,240),'Line two: Accuracy and Markdown output test.',fill='black',font=font)
img.save(p+'/sample.png'); img.save(p+'/sample.pdf',resolution=150)
