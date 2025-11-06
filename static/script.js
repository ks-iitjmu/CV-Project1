let currentStream = null;
let capturedImageData = null;
let uploadedFile = null;
let resultFilename = null;

// Tab switching
function switchTab(tabName) {
    // Update tab buttons
    const tabs = document.querySelectorAll('.tab-btn');
    tabs.forEach(tab => tab.classList.remove('active'));
    event.target.classList.add('active');

    // Update tab content
    const contents = document.querySelectorAll('.tab-content');
    contents.forEach(content => content.classList.remove('active'));
    document.getElementById(`${tabName}-tab`).classList.add('active');

    // Reset state
    resetState();
}

// Start camera
async function startCamera() {
    try {
        const video = document.getElementById('video');
        const skeleton = document.getElementById('camera-skeleton');
        const startBtn = document.getElementById('start-camera-btn');
        const captureBtn = document.getElementById('capture-btn');
        
        currentStream = await navigator.mediaDevices.getUserMedia({ 
            video: { facingMode: 'environment' },
            audio: false 
        });
        
        video.srcObject = currentStream;
        skeleton.style.display = 'none';
        video.style.display = 'block';
        
        startBtn.style.display = 'none';
        captureBtn.style.display = 'inline-block';
        
        document.getElementById('process-btn').disabled = true;
    } catch (error) {
        showError('Unable to access camera. Please check permissions.');
        console.error('Camera error:', error);
    }
}

// Capture image from camera
function captureImage() {
    const video = document.getElementById('video');
    const canvas = document.getElementById('canvas');
    const capturedImage = document.getElementById('captured-image');
    const previewContainer = document.getElementById('preview-container');
    const captureBtn = document.getElementById('capture-btn');
    const retakeBtn = document.getElementById('retake-btn');
    const processBtn = document.getElementById('process-btn');
    
    // Set canvas dimensions to match video
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    
    // Draw video frame to canvas
    const ctx = canvas.getContext('2d');
    ctx.drawImage(video, 0, 0);
    
    // Get image data
    capturedImageData = canvas.toDataURL('image/png');
    
    // Show preview
    capturedImage.src = capturedImageData;
    previewContainer.style.display = 'block';
    video.style.display = 'none';
    
    // Update buttons
    captureBtn.style.display = 'none';
    retakeBtn.style.display = 'inline-block';
    processBtn.disabled = false;
    
    // Stop camera stream
    if (currentStream) {
        currentStream.getTracks().forEach(track => track.stop());
        currentStream = null;
    }
}

// Retake photo
function retakePhoto() {
    const video = document.getElementById('video');
    const previewContainer = document.getElementById('preview-container');
    const captureBtn = document.getElementById('capture-btn');
    const retakeBtn = document.getElementById('retake-btn');
    const processBtn = document.getElementById('process-btn');
    
    capturedImageData = null;
    
    previewContainer.style.display = 'none';
    retakeBtn.style.display = 'none';
    processBtn.disabled = true;
    
    // Restart camera
    startCamera();
}

// Handle file selection
function handleFileSelect(event) {
    const file = event.target.files[0];
    if (!file) return;
    
    // Validate file type
    const validTypes = ['image/png', 'image/jpeg', 'image/jpg', 'image/gif', 'image/bmp'];
    if (!validTypes.includes(file.type)) {
        showError('Please select a valid image file (PNG, JPG, JPEG, GIF, BMP)');
        return;
    }
    
    // Validate file size (16MB)
    if (file.size > 16 * 1024 * 1024) {
        showError('File size must be less than 16MB');
        return;
    }
    
    uploadedFile = file;
    
    // Show preview
    const reader = new FileReader();
    reader.onload = function(e) {
        const previewImage = document.getElementById('preview-image');
        const imagePreview = document.getElementById('image-preview');
        const uploadArea = document.getElementById('upload-area');
        
        previewImage.src = e.target.result;
        imagePreview.style.display = 'block';
        uploadArea.style.display = 'none';
        
        document.getElementById('process-btn').disabled = false;
    };
    reader.readAsDataURL(file);
}

// Drag and drop handlers
const uploadArea = document.getElementById('upload-area');

uploadArea.addEventListener('dragover', (e) => {
    e.preventDefault();
    uploadArea.style.background = '#f8f9ff';
});

uploadArea.addEventListener('dragleave', (e) => {
    e.preventDefault();
    uploadArea.style.background = '';
});

uploadArea.addEventListener('drop', (e) => {
    e.preventDefault();
    uploadArea.style.background = '';
    
    const file = e.dataTransfer.files[0];
    if (file) {
        const fileInput = document.getElementById('file-input');
        const dataTransfer = new DataTransfer();
        dataTransfer.items.add(file);
        fileInput.files = dataTransfer.files;
        
        handleFileSelect({ target: fileInput });
    }
});

// Process image
async function processImage() {
    const targetLang = document.getElementById('target-lang').value;
    const formData = new FormData();
    
    formData.append('target_lang', targetLang);
    
    // Check which input method is active
    if (capturedImageData) {
        // Camera capture
        formData.append('image_data', capturedImageData);
    } else if (uploadedFile) {
        // File upload
        formData.append('image', uploadedFile);
    } else {
        showError('Please capture or upload an image first');
        return;
    }
    
    // Show loading overlay
    showLoading(true);
    
    try {
        const response = await fetch('/process', {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        
        if (response.ok && data.success) {
            // Display results
            displayResults(data);
        } else {
            showError(data.error || 'Failed to process image');
        }
    } catch (error) {
        showError('Network error. Please try again.');
        console.error('Error:', error);
    } finally {
        showLoading(false);
    }
}

// Display results
function displayResults(data) {
    const resultsSection = document.getElementById('results-section');
    const mainContent = document.querySelector('.main-content');
    const detectedText = document.getElementById('detected-text');
    const translatedText = document.getElementById('translated-text');
    const resultImage = document.getElementById('result-image');
    const targetLangBadge = document.getElementById('target-lang-badge');
    
    // Update content
    detectedText.textContent = data.detected_text;
    translatedText.textContent = data.translated_text;
    resultImage.src = data.result_image;
    targetLangBadge.textContent = data.target_language;
    
    // Store filename for download
    resultFilename = data.result_filename;
    
    // Show results section and remove centering
    resultsSection.style.display = 'block';
    mainContent.classList.remove('single-column');
    
    // Scroll to results
    resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

// Download result
function downloadResult() {
    if (resultFilename) {
        window.location.href = `/download/${resultFilename}`;
    }
}

// Show/hide loading overlay
function showLoading(show) {
    const overlay = document.getElementById('loading-overlay');
    overlay.style.display = show ? 'flex' : 'none';
}

// Show error message
function showError(message) {
    const errorElement = document.getElementById('error-message');
    errorElement.textContent = message;
    errorElement.style.display = 'block';
    
    // Auto-hide after 5 seconds
    setTimeout(() => {
        errorElement.style.display = 'none';
    }, 5000);
}

// Reset state
function resetState() {
    capturedImageData = null;
    uploadedFile = null;
    
    // Reset camera tab
    const video = document.getElementById('video');
    const skeleton = document.getElementById('camera-skeleton');
    const previewContainer = document.getElementById('preview-container');
    const startBtn = document.getElementById('start-camera-btn');
    const captureBtn = document.getElementById('capture-btn');
    const retakeBtn = document.getElementById('retake-btn');
    
    if (currentStream) {
        currentStream.getTracks().forEach(track => track.stop());
        currentStream = null;
    }
    
    skeleton.style.display = 'flex';
    video.style.display = 'none';
    previewContainer.style.display = 'none';
    startBtn.style.display = 'inline-block';
    captureBtn.style.display = 'none';
    retakeBtn.style.display = 'none';
    
    // Reset upload tab
    const uploadArea = document.getElementById('upload-area');
    const imagePreview = document.getElementById('image-preview');
    const fileInput = document.getElementById('file-input');
    
    uploadArea.style.display = 'block';
    imagePreview.style.display = 'none';
    fileInput.value = '';
    
    // Reset process button
    document.getElementById('process-btn').disabled = true;
    
    // Hide results and center input section
    const resultsSection = document.getElementById('results-section');
    const mainContent = document.querySelector('.main-content');
    resultsSection.style.display = 'none';
    mainContent.classList.add('single-column');
}

// Cleanup on page unload
window.addEventListener('beforeunload', () => {
    if (currentStream) {
        currentStream.getTracks().forEach(track => track.stop());
    }
});

// Initialize on page load
window.addEventListener('load', () => {
    const mainContent = document.querySelector('.main-content');
    mainContent.classList.add('single-column');
});
