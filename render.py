import fitz
p=fitz.open('arif physiology 1.pdf')[0]
p.get_pixmap(matrix=fitz.Matrix(1.5,1.5),alpha=False).save('test_input/arif_page1.png')
print('rendered')
