#!/bin/bash

# Translation Skill Build Script
# Packages the translation skill into a distributable .skill file

set -e

# Configuration
SKILL_NAME="translation-skill"
VERSION="1.0.0"
SOURCE_DIR="src/translation-skill"
OUTPUT_DIR="dist"
ARCHIVE_NAME="${SKILL_NAME}.skill"

echo "🌐 Building Translation Skill..."
echo "Version: $VERSION"

# Create output directory
mkdir -p "$OUTPUT_DIR"

# Clean previous builds
if [ -f "$OUTPUT_DIR/$ARCHIVE_NAME" ]; then
    echo "🧹 Removing previous build..."
    rm "$OUTPUT_DIR/$ARCHIVE_NAME"
fi

# Verify source directory exists
if [ ! -d "$SOURCE_DIR" ]; then
    echo "❌ Error: Source directory '$SOURCE_DIR' not found"
    exit 1
fi

# Create temporary build directory
BUILD_TEMP="build_temp"
mkdir -p "$BUILD_TEMP"

echo "📦 Copying skill files..."

# Copy all skill files to build directory
cp -r "$SOURCE_DIR"/* "$BUILD_TEMP/"

# Verify core files exist
if [ ! -f "$BUILD_TEMP/SKILL.md" ]; then
    echo "❌ Error: SKILL.md not found in source"
    rm -rf "$BUILD_TEMP"
    exit 1
fi

echo "📋 Skill files found:"
ls -la "$BUILD_TEMP"

# Create the skill archive
echo "🗜️  Creating skill archive..."
cd "$BUILD_TEMP"
tar -czf "../$OUTPUT_DIR/$ARCHIVE_NAME" .
cd ..

# Cleanup temporary directory
rm -rf "$BUILD_TEMP"

# Verify the archive was created
if [ -f "$OUTPUT_DIR/$ARCHIVE_NAME" ]; then
    ARCHIVE_SIZE=$(du -h "$OUTPUT_DIR/$ARCHIVE_NAME" | cut -f1)
    echo "✅ Build successful!"
    echo "📁 Output: $OUTPUT_DIR/$ARCHIVE_NAME"
    echo "📊 Size: $ARCHIVE_SIZE"
    echo ""
    echo "🚀 Installation instructions:"
    echo "   1. Import $ARCHIVE_NAME into Claude Desktop/Web"
    echo "   2. The skill will be available as 'translation-skill'"
    echo ""
    echo "📖 Usage examples:"
    echo "   - 'Translate this English email to formal Chinese:'"
    echo "   - 'Adapt this marketing slogan for Spanish audiences:'"
    echo "   - 'Translate this technical document to German:'"
else
    echo "❌ Build failed - archive not created"
    exit 1
fi

# Show archive contents for verification
echo ""
echo "📦 Archive contents:"
tar -tzf "$OUTPUT_DIR/$ARCHIVE_NAME" | head -20

echo ""
echo "🎉 Translation Skill build complete!"