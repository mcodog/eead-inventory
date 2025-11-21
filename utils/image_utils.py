"""
Image utilities for EAAD Inventory System
Handles image loading and placeholder generation
"""

from PIL import Image, ImageDraw, ImageFont, ImageTk
import os


def create_placeholder_image(width=200, height=200, text="No Image"):
    """Create a placeholder image"""
    # Create a light gray image
    img = Image.new('RGB', (width, height), color='#E8F4F8')

    # Draw border
    draw = ImageDraw.Draw(img)
    draw.rectangle([(0, 0), (width-1, height-1)], outline='#AEC6CF', width=2)

    # Draw diagonal lines
    draw.line([(0, 0), (width, height)], fill='#D4E7F4', width=1)
    draw.line([(0, height), (width, 0)], fill='#D4E7F4', width=1)

    # Try to add text (will use default font if custom font not available)
    try:
        # Calculate text size and position
        bbox = draw.textbbox((0, 0), text)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        position = ((width - text_width) // 2, (height - text_height) // 2)
        draw.text(position, text, fill='#78909C')
    except:
        pass

    return img


def load_item_image(image_path, size=(200, 200)):
    """
    Load an item image with fallback to placeholder
    Returns PIL Image object
    """
    if image_path and os.path.exists(image_path):
        try:
            img = Image.open(image_path)
            img.thumbnail(size, Image.Resampling.LANCZOS)
            return img
        except Exception as e:
            print(f"Error loading image {image_path}: {e}")
            return create_placeholder_image(*size)
    else:
        return create_placeholder_image(*size)


def get_photo_image(image_path, size=(200, 200)):
    """
    Get a PhotoImage for display in Tkinter
    Handles missing images gracefully
    """
    img = load_item_image(image_path, size)
    return ImageTk.PhotoImage(img)
