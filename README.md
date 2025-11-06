# 📸 Text Detection & Translation Web App

A powerful computer vision web application that detects text from images and translates it to your desired language. Built with Flask, OpenCV, Tesseract OCR, and modern web technologies.

## ✨ Features

- 📷 **Camera Capture**: Take photos directly from your webcam
- 📁 **File Upload**: Upload images from your device
- 🔍 **Text Detection**: Automatic text detection using Tesseract OCR
- 🌍 **Multi-language Translation**: Translate detected text to 30+ languages
- 🖼️ **Result Image**: Get an image with the original photo and translated text overlay
- 📥 **Download Results**: Download the result image with translations
- 📱 **Responsive Design**: Works on desktop, tablet, and mobile devices

## 🚀 Technologies & Languages Used

### Languages
- **Python 3.8+**: Backend application logic
- **JavaScript (ES6)**: Frontend interactivity and camera controls
- **HTML5**: Web page structure and templates
- **CSS3**: Styling and responsive design
- **Shell Script (Bash)**: Font installation automation

### Frameworks & Libraries
- **Backend**: 
  - Flask 3.0.0 - Web framework
  - Werkzeug 3.0.1 - WSGI utilities
- **Computer Vision & OCR**: 
  - OpenCV 4.8.1 - Image processing
  - Tesseract OCR - Text detection
  - Pytesseract 0.3.10 - Python wrapper for Tesseract
- **Image Processing**: 
  - PIL/Pillow 10.1.0 - Image manipulation
  - NumPy 1.24.3 - Array processing
- **Translation**: 
  - Deep Translator 1.11.4 - Multi-language translation API
- **Frontend**: 
  - MediaDevices API - Camera access
  - Fetch API - AJAX requests

## 📋 Prerequisites

Before running this application, make sure you have the following installed:

- Python 3.8 or higher
- Tesseract OCR
- Fonts supporting Unicode (for Hindi, Arabic, etc.)
- pip (Python package manager)

### Installing Tesseract OCR

#### Ubuntu/Debian:
```bash
sudo apt-get update
sudo apt-get install tesseract-ocr
sudo apt-get install libtesseract-dev
```

#### macOS:
```bash
brew install tesseract
```

#### Windows:
Download and install from: https://github.com/UB-Mannheim/tesseract/wiki

### Installing Fonts for Multi-language Support (Hindi, Arabic, etc.)

#### Ubuntu/Debian (Automated):
```bash
./install_fonts.sh
```

#### Or Manual Installation:
```bash
sudo apt-get update
sudo apt-get install -y fonts-noto fonts-noto-core fonts-lohit-deva fonts-gargi fonts-indic
sudo fc-cache -f -v
```

#### macOS:
```bash
brew tap homebrew/cask-fonts
brew install --cask font-noto-sans
```

#### Windows:
Download and install Noto Sans fonts from: https://fonts.google.com/noto

## 🛠️ Installation

1. **Clone or navigate to the project directory**:
```bash
cd /home/ksiitjmu/Documents/CV/project1
```

2. **Create a virtual environment** (recommended):
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install Python dependencies**:
```bash
pip install -r requirements.txt
```

4. **Install fonts for multi-language support (IMPORTANT for Hindi, Arabic, etc.)**:
```bash
./install_fonts.sh
```

5. **Verify Tesseract installation**:
```bash
tesseract --version
```

## 🎮 Usage

1. **Start the Flask application**:
```bash
python app.py
```

2. **Open your web browser** and navigate to:
```
http://localhost:5000
```

3. **Use the application**:
   - **Camera Tab**: Click "Start Camera" to enable your webcam, then "Capture Photo"
   - **Upload Tab**: Click to upload or drag & drop an image file
   - Select your desired translation language from the dropdown
   - Click "Detect & Translate" to process the image
   - View the detected text, translated text, and result image
   - Download the result image if needed

## 📁 Project Structure

```
project1/
├── app.py                  # Flask application (main backend)
├── requirements.txt        # Python dependencies
├── .gitignore             # Git ignore file
├── README.md              # This file
├── static/                # Static files
│   ├── style.css         # Application styling
│   └── script.js         # Frontend JavaScript
├── templates/             # HTML templates
│   └── index.html        # Main web interface
├── uploads/               # Temporary uploaded images
│   └── .gitkeep
└── results/               # Generated result images
    └── .gitkeep
```

## 🌐 Supported Languages

The application supports translation to 30+ languages including:

- English, Spanish, French, German, Italian
- Portuguese, Russian, Japanese, Korean
- Chinese (Simplified & Traditional)
- Arabic, Hindi, Bengali, Punjabi
- Telugu, Tamil, Marathi, Gujarati, Urdu
- Dutch, Turkish, Polish, Ukrainian
- Vietnamese, Thai, Indonesian, Malay, Filipino
- And more!

## 🎨 Features in Detail

### Text Detection
- Uses Tesseract OCR for accurate text recognition
- Supports multiple languages in source images
- Handles various fonts and text orientations

### Translation
- Powered by Google Translate via deep-translator
- Automatic source language detection
- High-quality translations for all supported languages

### Image Processing
- Creates visually appealing result images
- Adds semi-transparent overlay for better readability
- Maintains original image quality
- Supports common image formats (PNG, JPG, JPEG, GIF, BMP)

### User Interface
- Modern, gradient-based design
- Intuitive tab-based navigation
- Real-time camera preview
- Drag-and-drop file upload
- Responsive layout for all devices
- Loading indicators and error handling

## 🔧 Configuration

You can customize the application by modifying these settings in `app.py`:

- `MAX_CONTENT_LENGTH`: Maximum file upload size (default: 16MB)
- `ALLOWED_EXTENSIONS`: Allowed image file types
- Port and host settings in `app.run()`

## 🐛 Troubleshooting

### Camera not working
- Ensure your browser has permission to access the camera
- Use HTTPS or localhost (HTTP) - cameras don't work on HTTP in production
- Check if another application is using the camera

### Tesseract not found
- Make sure Tesseract is installed and in your PATH
- On Linux, install with: `sudo apt-get install tesseract-ocr`
- Verify with: `tesseract --version`

### No text detected
- Ensure the image has clear, readable text
- Try images with higher contrast
- Check that the text is in a language supported by Tesseract

### Translation errors
- Check your internet connection (required for translation)
- Verify the target language code is supported
- Some languages may have limited translation quality

## 📝 Notes

- Images are temporarily stored in the `uploads/` directory
- Result images are saved in the `results/` directory
- Both directories are automatically created on startup
- Files are named with timestamps to avoid conflicts

## 🔒 Security Considerations

- File size is limited to 16MB to prevent abuse
- Only specific image formats are allowed
- Uploaded files are validated before processing
- Consider adding authentication for production use

## 🚀 Future Enhancements

Potential features to add:
- Batch processing of multiple images
- OCR confidence scores display
- Support for PDF files
- Text-to-speech for translations
- Save translation history
- User accounts and preferences
- API endpoints for integration
- Support for more OCR engines

## 📄 License

This project is created for educational purposes.

## 🤝 Contributing

Feel free to fork this project and submit pull requests for any improvements!

## 📧 Contact

For questions or suggestions, please open an issue in the repository.

---

**Enjoy detecting and translating text! 🎉**
