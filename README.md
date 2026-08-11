# 🏦 Indian Currency Authenticator

A web-based application that uses computer vision and image analysis to verify if Indian currency notes are authentic or counterfeit, detect denomination, check circulation status, and provide confidence scores.

## ✨ Features

### Core Functionality
- **🔍 Authentication Detection**: Identifies authentic vs counterfeit Indian currency notes
- **💰 Denomination Recognition**: Detects all Indian currency denominations (₹5 to ₹2000)
- **📊 Confidence Scoring**: Provides confidence percentage for each prediction
- **🔄 Circulation Status**: Shows if denomination is currently in active circulation
- **📸 Multiple Input Methods**: Upload images or capture via camera
- **📋 Detailed Analysis**: Comprehensive feature breakdown of detection factors

## 📦 Tech Stack

- **Backend**: Flask (Python)
- **Frontend**: HTML5, CSS3, JavaScript
- **Computer Vision**: OpenCV, NumPy, scikit-image
- **Image Processing**: Pillow
- **Compatibility**: Windows, macOS, Linux

## 🎯 Supported Denominations

| Denomination | Color | Status |
|---|---|---|
| ₹10 | Brown & Red | ✅ Active |
| ₹20 | Red & Purple | ✅ Active |
| ₹50 | Blue & Green | ✅ Active |
| ₹100 | Red & Purple | ✅ Active |
| ₹200 | Yellow & Gold | ✅ Active |
| ₹500 | Pink & Purple | ✅ Active |
| ₹2000 | Magenta | ❌ Withdrawn |



## 📁 Project Files

```
currency-detector/
├── app.py                              # Main Flask backend
├── requirements.txt                    # Python dependencies
├── INSTALLATION_AND_SETUP_GUIDE.md    # Detailed setup guide
├── README.md                           # This file
├── run.bat                             # Windows startup script
├── templates/
│   └── index.html                     # Web interface
└── static/
    ├── style.css                       # Styling
    └── script.js                       # JavaScript logic
```

## 🔧 System Requirements

- **OS**: Windows 10+, macOS, Linux
- **Python**: 3.8+
- **RAM**: 4GB minimum
- **Browser**: Chrome, Firefox, Safari, Edge
- **Storage**: 500MB

## 🚀 Running the Application

1. **Start the Flask server**:
```bash
python app.py
```

2. **Open your browser** and navigate to:
```
http://localhost:5000
```

3. **The application will be ready** with:
   - Upload interface
   - Camera capture option
   - Real-time analysis display

## 📱 How to Use

### Upload Image
1. Click the **"📷 Upload Image"** button or drag and drop an image
2. Wait for analysis (typically 2-3 seconds)
3. View results including:
   - Authenticity status (AUTHENTIC/COUNTERFEIT)
   - Detected denomination
   - Confidence percentage
   - Circulation status
   - Detected features

## 🔬 Detection Algorithm

The application uses advanced image processing techniques:

1. **Contrast Analysis**: Checks if image contrast falls within normal ranges for real currency
2. **Brightness Uniformity**: Analyzes brightness distribution across the image
3. **Edge Detection**: Detects security patterns and embossing features
4. **Color Analysis**: Examines color saturation levels typical of genuine notes
5. **Texture Analysis**: Uses SIFT feature detection to identify intricate security details
6. **Noise Detection**: Analyzes image noise levels to identify printing quality issues

## 📊 Understanding Results

### Status Badge
- **AUTHENTIC** (Green): Note passes authenticity checks with high confidence
- **COUNTERFEIT** (Red): Note shows signs of being fake or poor quality

### Confidence Score
- **90-100%**: Very high confidence in result
- **80-90%**: High confidence
- **70-80%**: Moderate confidence
- **Below 70%**: Low confidence (may need manual verification)

### Detected Features
Shows specific characteristics analyzed:
- Image contrast levels
- Brightness patterns
- Security pattern complexity
- Color saturation
- Texture detail richness
- Noise levels

### Circulation Status
- **✓ In Active Circulation**: The denomination is currently in use
- **⚠️ Withdrawn**: The denomination is no longer in circulation (like ₹2000)

## 📁 Project Structure

```
currency-detector/
├── app.py                  # Flask application & detection logic
├── requirements.txt        # Python dependencies
├── templates/
│   └── index.html         # Main HTML interface
└── static/
    ├── style.css          # Styling and animations
    └── script.js          # Frontend functionality
```


**Note**: This application requires an active internet connection initially for downloading models. After setup, it can work offline for local currency analysis.
