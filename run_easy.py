import easyocr
print('loading')
r=easyocr.Reader(['en'],gpu=False,verbose=True,model_storage_directory='models',user_network_directory='models')
print('loaded')
print(r.readtext('test_input/sample.png'))
