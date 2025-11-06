from flask import Flask, render_template, request, jsonify, send_file
import os
import cv2
import pytesseract
from PIL import Image, ImageDraw, ImageFont
import numpy as np
from deep_translator import GoogleTranslator
from werkzeug.utils import secure_filename
import base64
from io import BytesIO
import time

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['RESULT_FOLDER'] = 'results'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp'}

LANGUAGES = {
    'en': 'English',
    'es': 'Spanish',
    'fr': 'French',
    'de': 'German',
    'it': 'Italian',
    'pt': 'Portuguese',
    'ru': 'Russian',
    'ko': 'Korean',
    'ar': 'Arabic',
    'hi': 'Hindi',
    'bn': 'Bengali',
    'pa': 'Punjabi',
    'te': 'Telugu',
    'ta': 'Tamil',
    'mr': 'Marathi',
    'gu': 'Gujarati',
    'ur': 'Urdu',
    'nl': 'Dutch',
    'tr': 'Turkish',
    'pl': 'Polish',
    'uk': 'Ukrainian',
    'vi': 'Vietnamese',
    'id': 'Indonesian',
    'ms': 'Malay'
}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def detect_text_from_image(image_path):
    try:
        img = cv2.imread(image_path)
        
        rgb_img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        
        data = pytesseract.image_to_data(rgb_img, output_type=pytesseract.Output.DICT)
        
        detected_text = pytesseract.image_to_string(rgb_img)
        
        return detected_text.strip(), data, img
    except Exception as e:
        print(f"Error in text detection: {e}")
        return None, None, None

def translate_text(text, target_lang):
    try:
        if not text or text.strip() == "":
            return ""
        translator = GoogleTranslator(source='auto', target=target_lang)
        translated = translator.translate(text)
        return translated
    except Exception as e:
        print(f"Error in translation: {e}")
        return f"Translation error: {str(e)}"

def create_result_image(original_img, detected_text, translated_text, target_lang):
    try:
        img_rgb = cv2.cvtColor(original_img, cv2.COLOR_BGR2RGB)
        pil_img = Image.fromarray(img_rgb)
        
        img_width, img_height = pil_img.size
        
        min_width = 800
        if img_width < min_width:
            scale_factor = min_width / img_width
            new_width = int(img_width * scale_factor)
            new_height = int(img_height * scale_factor)
            pil_img = pil_img.resize((new_width, new_height), Image.Resampling.LANCZOS)
            img_width, img_height = new_width, new_height
        
        extra_height = max(250, int(img_height * 0.35))
        canvas_height = img_height + extra_height
        canvas = Image.new('RGB', (img_width, canvas_height), (255, 255, 255))
        
        canvas.paste(pil_img, (0, 0))
        
        gradient = Image.new('RGB', (img_width, extra_height), (255, 255, 255))
        draw_gradient = ImageDraw.Draw(gradient)
        
        # Dark slate gradient to match UI theme
        for i in range(extra_height):
            r = int(15 + (51 - 15) * (i / extra_height))    # 0f -> 33
            g = int(23 + (65 - 23) * (i / extra_height))    # 17 -> 41
            b = int(42 + (85 - 42) * (i / extra_height))    # 2a -> 55
            draw_gradient.rectangle([(0, i), (img_width, i + 1)], fill=(r, g, b))
        
        canvas.paste(gradient, (0, img_height))
        
        draw = ImageDraw.Draw(canvas)
        
        font_size = 24
        font_size_bold = 28
        font_size_large = 32
        font = None
        font_bold = None
        font_large = None
        
        devanagari_languages = ['hi', 'mr', 'ne', 'sa']  # Hindi, Marathi, Nepali, Sanskrit
        # Languages that need Bengali script
        bengali_languages = ['bn', 'as']  # Bengali, Assamese
        # Languages that need Tamil script
        tamil_languages = ['ta']
        # Languages that need Telugu script
        telugu_languages = ['te']
        # Languages that need Gujarati script
        gujarati_languages = ['gu']
        # Languages that need Punjabi script
        punjabi_languages = ['pa']
        # Languages that need Arabic script
        arabic_languages = ['ar', 'ur', 'fa']  # Arabic, Urdu, Farsi
        
        # Select font paths based on target language
        if target_lang in devanagari_languages:
            # Use Devanagari fonts for Hindi and related languages
            font_paths = [
                "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf",
                "/usr/share/fonts/truetype/noto/NotoSansDevanagariUI-Regular.ttf",
                "/usr/share/fonts/truetype/lohit-devanagari/Lohit-Devanagari.ttf",
                "/usr/share/fonts/truetype/Gargi/Gargi.ttf",
            ]
            bold_font_paths = [
                "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Bold.ttf",
                "/usr/share/fonts/truetype/noto/NotoSansDevanagariUI-Bold.ttf",
            ]
        elif target_lang in bengali_languages:
            font_paths = [
                "/usr/share/fonts/truetype/noto/NotoSansBengali-Regular.ttf",
                "/usr/share/fonts/truetype/lohit-bengali/Lohit-Bengali.ttf",
            ]
            bold_font_paths = ["/usr/share/fonts/truetype/noto/NotoSansBengali-Bold.ttf"]
        elif target_lang in tamil_languages:
            font_paths = [
                "/usr/share/fonts/truetype/noto/NotoSansTamil-Regular.ttf",
                "/usr/share/fonts/truetype/lohit-tamil/Lohit-Tamil.ttf",
            ]
            bold_font_paths = ["/usr/share/fonts/truetype/noto/NotoSansTamil-Bold.ttf"]
        elif target_lang in telugu_languages:
            font_paths = [
                "/usr/share/fonts/truetype/noto/NotoSansTelugu-Regular.ttf",
                "/usr/share/fonts/truetype/lohit-telugu/Lohit-Telugu.ttf",
            ]
            bold_font_paths = ["/usr/share/fonts/truetype/noto/NotoSansTelugu-Bold.ttf"]
        elif target_lang in gujarati_languages:
            font_paths = [
                "/usr/share/fonts/truetype/noto/NotoSansGujarati-Regular.ttf",
                "/usr/share/fonts/truetype/lohit-gujarati/Lohit-Gujarati.ttf",
            ]
            bold_font_paths = ["/usr/share/fonts/truetype/noto/NotoSansGujarati-Bold.ttf"]
        elif target_lang in punjabi_languages:
            font_paths = [
                "/usr/share/fonts/truetype/noto/NotoSansGurmukhi-Regular.ttf",
                "/usr/share/fonts/truetype/lohit-punjabi/Lohit-Gurmukhi.ttf",
            ]
            bold_font_paths = ["/usr/share/fonts/truetype/noto/NotoSansGurmukhi-Bold.ttf"]
        elif target_lang in arabic_languages:
            font_paths = [
                "/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf",
                "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Regular.ttf",
            ]
            bold_font_paths = ["/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf"]
        else:
            # Use general fonts for European and other languages (French, Spanish, German, etc.)
            font_paths = [
                "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
                "/usr/share/fonts/opentype/noto/NotoSans-Regular.ttf",
                "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
            ]
            bold_font_paths = [
                "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
                "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            ]
        
        # Try each font path
        for font_path in font_paths:
            try:
                if os.path.exists(font_path):
                    font = ImageFont.truetype(font_path, font_size)
                    font_large = ImageFont.truetype(font_path, font_size_large)
                    
                    # Try to get bold version from bold_font_paths
                    font_bold_found = False
                    for bold_path in bold_font_paths:
                        if os.path.exists(bold_path):
                            try:
                                font_bold = ImageFont.truetype(bold_path, font_size_bold)
                                font_bold_found = True
                                break
                            except:
                                continue
                    
                    # If no bold font found, use regular font in bold size
                    if not font_bold_found:
                        font_bold = ImageFont.truetype(font_path, font_size_bold)
                    
                    break
            except Exception as e:
                continue
        
        # If no font found, use default
        if font is None:
            font = ImageFont.load_default()
            font_bold = ImageFont.load_default()
            font_large = ImageFont.load_default()
        
        # Load English font for labels (header and watermark)
        english_font = None
        english_font_bold = None
        english_font_paths = [
            "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        ]
        
        for ef_path in english_font_paths:
            try:
                if os.path.exists(ef_path):
                    english_font = ImageFont.truetype(ef_path, font_size)
                    # Try bold version
                    ef_bold = ef_path.replace("Regular", "Bold")
                    if os.path.exists(ef_bold):
                        english_font_bold = ImageFont.truetype(ef_bold, font_size_bold)
                    else:
                        english_font_bold = ImageFont.truetype(ef_path, font_size_bold)
                    break
            except:
                continue
        
        if english_font is None:
            english_font = font
            english_font_bold = font_bold
        
        # Draw decorative elements
        margin = 30
        y_text = img_height + 20
        
        # Draw a decorative top border line
        draw.line([(margin, y_text), (img_width - margin, y_text)], fill=(255, 255, 255), width=3)
        y_text += 15
        
        # Add language label - use English font for label
        lang_name = LANGUAGES.get(target_lang, target_lang)
        header_text = f"Translation: {lang_name}"
        
        # Draw text with shadow for better visibility - using English font
        shadow_offset = 2
        draw.text((margin + shadow_offset, y_text + shadow_offset), header_text, fill=(0, 0, 0, 128), font=english_font_bold)
        draw.text((margin, y_text), header_text, fill=(255, 255, 255), font=english_font_bold)
        y_text += 45
        
        # Add a subtle divider
        draw.line([(margin, y_text), (img_width - margin, y_text)], fill=(255, 255, 255, 180), width=1)
        y_text += 15
        
        # Wrap and draw translated text with better spacing
        wrapped_text = wrap_text(translated_text, img_width - 2 * margin - 20, draw, font_large)
        
        # Calculate how many lines we can fit
        line_height = 40
        max_lines = min(len(wrapped_text), (extra_height - (y_text - img_height) - 20) // line_height)
        
        for i, line in enumerate(wrapped_text[:max_lines]):
            # Draw shadow for depth
            draw.text((margin + shadow_offset, y_text + shadow_offset), line, fill=(0, 0, 0, 100), font=font_large)
            # Draw main text
            draw.text((margin, y_text), line, fill=(255, 255, 255), font=font_large)
            y_text += line_height
        
        # If text is too long, add ellipsis
        if len(wrapped_text) > max_lines:
            ellipsis = "..."
            draw.text((margin + shadow_offset, y_text - line_height + shadow_offset), ellipsis, fill=(0, 0, 0, 100), font=font_large)
            draw.text((margin, y_text - line_height), ellipsis, fill=(255, 255, 255), font=font_large)
        
        # Add a watermark/branding at the bottom right - use English font
        watermark = "Text Translator"
        watermark_font_size = 18
        
        # Use the already loaded English font for watermark
        try:
            watermark_font = ImageFont.truetype(english_font_paths[0], watermark_font_size) if os.path.exists(english_font_paths[0]) else english_font
        except:
            watermark_font = english_font
        
        # Get watermark size
        bbox = draw.textbbox((0, 0), watermark, font=watermark_font)
        watermark_width = bbox[2] - bbox[0]
        watermark_x = img_width - watermark_width - margin
        watermark_y = canvas_height - 35
        
        draw.text((watermark_x, watermark_y), watermark, fill=(255, 255, 255, 200), font=watermark_font)
        
        return canvas
        
    except Exception as e:
        print(f"Error creating result image: {e}")
        import traceback
        traceback.print_exc()
        return pil_img

def wrap_text(text, max_width, draw, font):
    """Wrap text to fit within max_width"""
    words = text.split()
    lines = []
    current_line = []
    
    for word in words:
        test_line = ' '.join(current_line + [word])
        bbox = draw.textbbox((0, 0), test_line, font=font)
        width = bbox[2] - bbox[0]
        
        if width <= max_width:
            current_line.append(word)
        else:
            if current_line:
                lines.append(' '.join(current_line))
                current_line = [word]
            else:
                lines.append(word)
    
    if current_line:
        lines.append(' '.join(current_line))
    
    return lines

@app.route('/')
def index():
    return render_template('index.html', languages=LANGUAGES)

@app.route('/process', methods=['POST'])
def process_image():
    try:
        target_lang = request.form.get('target_lang', 'en')
        
        # Check if image is uploaded or captured
        if 'image' in request.files:
            # File upload
            file = request.files['image']
            if file.filename == '':
                return jsonify({'error': 'No file selected'}), 400
            
            if file and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                timestamp = str(int(time.time()))
                filename = f"{timestamp}_{filename}"
                filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                file.save(filepath)
        elif 'image_data' in request.form:
            # Camera capture (base64 data)
            image_data = request.form['image_data']
            # Remove data URL prefix
            image_data = image_data.split(',')[1]
            image_bytes = base64.b64decode(image_data)
            
            timestamp = str(int(time.time()))
            filename = f"capture_{timestamp}.png"
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            
            with open(filepath, 'wb') as f:
                f.write(image_bytes)
        else:
            return jsonify({'error': 'No image provided'}), 400
        
        # Detect text from image
        detected_text, ocr_data, original_img = detect_text_from_image(filepath)
        
        if detected_text is None:
            return jsonify({'error': 'Failed to detect text from image'}), 500
        
        if not detected_text or detected_text.strip() == "":
            return jsonify({'error': 'No text detected in the image'}), 400
        
        # Translate text
        translated_text = translate_text(detected_text, target_lang)
        
        # Create result image
        result_img = create_result_image(original_img, detected_text, translated_text, target_lang)
        
        # Save result image
        result_filename = f"result_{timestamp}.png"
        result_path = os.path.join(app.config['RESULT_FOLDER'], result_filename)
        result_img.save(result_path)
        
        # Convert result image to base64 for display
        buffered = BytesIO()
        result_img.save(buffered, format="PNG")
        img_str = base64.b64encode(buffered.getvalue()).decode()
        
        return jsonify({
            'success': True,
            'detected_text': detected_text,
            'translated_text': translated_text,
            'result_image': f"data:image/png;base64,{img_str}",
            'result_filename': result_filename,
            'target_language': LANGUAGES.get(target_lang, target_lang)
        })
    
    except Exception as e:
        print(f"Error processing image: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/download/<filename>')
def download_result(filename):
    """Download the result image"""
    try:
        filepath = os.path.join(app.config['RESULT_FOLDER'], filename)
        return send_file(filepath, as_attachment=True)
    except Exception as e:
        return jsonify({'error': str(e)}), 404

if __name__ == '__main__':
    # Create necessary directories
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(app.config['RESULT_FOLDER'], exist_ok=True)
    
    app.run(debug=True, host='0.0.0.0', port=5000)
