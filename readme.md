# Host a Text Converter
# PDF / Image File to Text Converter
Demo screenshot:
<img width="917" height="1257" alt="Image" src="https://github.com/user-attachments/assets/879ae486-ad3d-45b9-b14d-4e1dc1710d3e" />

# Prerequisite

The following should be installed already before setup.
- Python3

Requirements:
```
pip install -r requirements.txt
```
Tesseract installer:
https://github.com/UB-Mannheim/tesseract/wiki (Install the required language)

poppler-windows
https://github.com/oschwartz10612/poppler-windows/releases

Update TESSERACT & POPPLER PATHS (UPDATE IF NEEDED)
```
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
POPPLER_PATH = r'C:\poppler\Library\bin'
```

# Program

Running from the downloaded directory:
```
python main.py
```

# Program test

Open:
```
http://127.0.0.1:5000
```
Upload a PDF / Image file → All pages show, lazy-load, keyboard, zoom work
