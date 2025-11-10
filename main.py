import os
import base64
from io import BytesIO
from flask import Flask, render_template, request, flash, redirect
from werkzeug.utils import secure_filename
from PIL import Image
import pytesseract
from pdf2image import convert_from_path
import tempfile

# -------------------------------------------------
# Flask App Setup
# -------------------------------------------------
app = Flask(__name__)
app.secret_key = 'change_me_in_production'  # Change for security
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50 MB max upload

# -------------------------------------------------
# TESSERACT & POPPLER PATHS (UPDATE IF NEEDED)
# -------------------------------------------------
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
POPPLER_PATH = r'C:\poppler\Library\bin'

# -------------------------------------------------
# Allowed file extensions
# -------------------------------------------------
ALLOWED_EXT = {'pdf', 'png', 'jpg', 'jpeg', 'tif', 'tiff', 'bmp', 'gif'}

def allowed_file(fname):
    return '.' in fname and fname.rsplit('.', 1)[1].lower() in ALLOWED_EXT

# -------------------------------------------------
# Convert PDF → List of PIL Images
# -------------------------------------------------
def pdf_to_images(pdf_path, dpi=300):
    return convert_from_path(pdf_path, dpi=dpi, poppler_path=POPPLER_PATH)

# -------------------------------------------------
# OCR on a single PIL image
# -------------------------------------------------
def ocr_image(pil_img, lang='eng'):
    cfg = f'--oem 3 --psm 6 -l {lang}'
    return pytesseract.image_to_string(pil_img, config=cfg)

# -------------------------------------------------
# Process file: returns (text, list_of_PIL_images)
# -------------------------------------------------
def process_file(path, lang='eng'):
    ext = os.path.splitext(path)[1].lower()
    if ext == '.pdf':
        imgs = pdf_to_images(path)
        txt = ""
        for i, img in enumerate(imgs, 1):
            txt += f"\n--- Page {i}/{len(imgs)} ---\n{ocr_image(img, lang)}\n"
        return txt, imgs
    else:
        img = Image.open(path)
        return ocr_image(img, lang), [img]

# -------------------------------------------------
# Convert PIL Image → Base64 data URI (PNG)
# -------------------------------------------------
def img_to_b64(pil_img):
    buf = BytesIO()
    pil_img.save(buf, format='PNG')
    b64 = base64.b64encode(buf.getvalue()).decode()
    return f"data:image/png;base64,{b64}"

# -------------------------------------------------
# Main Route
# -------------------------------------------------
@app.route('/', methods=['GET', 'POST'])
def index():
    preview_list = None      # List of base64 strings
    extracted_text = None
    filename = None
    lang = 'eng'

    if request.method == 'POST':
        if 'file' not in request.files:
            flash('No file part')
            return redirect(request.url)

        file = request.files['file']
        if file.filename == '':
            flash('No selected file')
            return redirect(request.url)

        if file and allowed_file(file.filename):
            lang = request.form.get('lang', 'eng')
            filename = secure_filename(file.filename)

            # Save to temp
            tmp_path = os.path.join(tempfile.gettempdir(), filename)
            file.save(tmp_path)

            try:
                text, preview_imgs = process_file(tmp_path, lang)
                extracted_text = text
                preview_list = [img_to_b64(img) for img in preview_imgs]
                flash('OCR completed successfully!')
            except Exception as e:
                flash(f'Error during OCR: {e}')
            finally:
                if os.path.exists(tmp_path):
                    os.remove(tmp_path)
        else:
            flash('Unsupported file type. Use PDF or image.')

    return render_template(
        'upload.html',
        preview_list=preview_list,
        text=extracted_text,
        filename=filename,
        lang=lang
    )

# -------------------------------------------------
# Auto-create templates folder (helpful for copy-paste)
# -------------------------------------------------
if __name__ == '__main__':
    os.makedirs('templates', exist_ok=True)
    print("Starting OCR Web App at http://127.0.0.1:5000")
    app.run(debug=True, port=5000)