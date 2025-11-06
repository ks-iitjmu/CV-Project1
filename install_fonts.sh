#!/bin/bash
# Install fonts for Hindi and other Indic language support

echo "Installing fonts for multi-language support..."

# Update package list
sudo apt-get update

# Install Noto fonts (supports Hindi, Bengali, Tamil, Telugu, and many more languages)
echo "Installing Noto Sans fonts..."
sudo apt-get install -y fonts-noto fonts-noto-core fonts-noto-ui-core

# Install Devanagari fonts (for Hindi, Marathi, Sanskrit)
echo "Installing Devanagari fonts for Hindi..."
sudo apt-get install -y fonts-lohit-deva fonts-gargi

# Install additional Indic fonts
echo "Installing additional Indic language fonts..."
sudo apt-get install -y \
    fonts-indic \
    fonts-noto-cjk \
    fonts-noto-color-emoji

# Refresh font cache
echo "Refreshing font cache..."
sudo fc-cache -f -v

echo ""
echo "✅ Font installation complete!"
echo ""
echo "Installed fonts support:"
echo "  - Hindi (Devanagari)"
echo "  - Bengali"
echo "  - Tamil"
echo "  - Telugu"
echo "  - Gujarati"
echo "  - Punjabi"
echo "  - Marathi"
echo "  - And many more languages!"
echo ""
echo "You can now run the application with: python app.py"
