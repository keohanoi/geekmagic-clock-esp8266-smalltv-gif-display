#!/usr/bin/env python3
from PIL import Image
import sys

def rgb_to_rgb565(r, g, b):
    """Convert RGB888 to RGB565"""
    return ((r & 0xF8) << 8) | ((g & 0xFC) << 3) | (b >> 3)

def rgb565_to_rgb888(rgb565):
    """Convert RGB565 back to RGB888 for better matching"""
    r = ((rgb565 >> 11) & 0x1F) << 3
    g = ((rgb565 >> 5) & 0x3F) << 2
    b = (rgb565 & 0x1F) << 3
    # Expand to full 8-bit range
    r |= r >> 5
    g |= g >> 6
    b |= b >> 5
    return (r, g, b)

def convert_gif(filename):
    im = Image.open(filename)

    frames = []

    # Extract all frames
    try:
        while True:
            # Keep original colors, just resize
            frame = im.convert('RGB')
            frame = frame.resize((80, 80), Image.LANCZOS)  # Use LANCZOS for better quality
            frames.append(frame)
            im.seek(im.tell() + 1)
    except EOFError:
        pass

    # Create a better palette by converting to RGB565 space first
    # This ensures our palette matches what will actually display
    all_pixels = []
    for frame in frames:
        for pixel in frame.getdata():
            # Convert through RGB565 to match display colors
            rgb565 = rgb_to_rgb565(*pixel)
            rgb888 = rgb565_to_rgb888(rgb565)
            all_pixels.append(rgb888)

    # Create a temporary image with RGB565-corrected pixels
    temp_img = Image.new('RGB', (len(all_pixels), 1))
    temp_img.putdata(all_pixels)

    # Quantize to 256 colors using median cut algorithm
    quantized = temp_img.quantize(colors=256, method=2, dither=0)

    # Extract the 256-color palette
    palette_data = quantized.getpalette()
    palette = []
    for i in range(256):
        r, g, b = palette_data[i*3:(i+1)*3]
        palette.append((r, g, b))

    print(f"// GIF: {len(frames)} frames, {len(palette)} colors")
    print(f"#define NUM_FRAMES {len(frames)}")
    print(f"#define DELAY {im.info.get('duration', 50)}")
    print()

    # Output palette in RGB565 format
    print("const uint16_t palette[] PROGMEM = {")
    for i, (r, g, b) in enumerate(palette):
        rgb565 = rgb_to_rgb565(r, g, b)
        print(f"  0x{rgb565:04X},", end="")
        if (i + 1) % 8 == 0:
            print()
    print("\n};")
    print()

    # Output frame data - quantize each frame to the palette
    print("const byte frameData[NUM_FRAMES][6400] PROGMEM = {")
    for frame_idx, frame in enumerate(frames):
        print(f"  {{ // Frame {frame_idx}")

        # Convert frame through RGB565 space
        frame_rgb565 = Image.new('RGB', frame.size)
        pixels_565 = []
        for pixel in frame.getdata():
            rgb565 = rgb_to_rgb565(*pixel)
            rgb888 = rgb565_to_rgb888(rgb565)
            pixels_565.append(rgb888)
        frame_rgb565.putdata(pixels_565)

        # Quantize this frame using our palette with dithering for better colors
        frame_quantized = frame_rgb565.quantize(palette=quantized, dither=1)
        pixels = list(frame_quantized.getdata())

        for i, idx in enumerate(pixels):
            if i % 16 == 0:
                print("    ", end="")
            print(f"{idx}", end="")
            if i < len(pixels) - 1:
                print(",", end="")
            if (i + 1) % 16 == 0 and i < len(pixels) - 1:
                print()
        print()
        print("  }", end="")
        if frame_idx < len(frames) - 1:
            print(",")
        else:
            print()
    print("};")

if __name__ == "__main__":
    convert_gif("/Users/mason/smalltv/fullscreen.gif", 240, 240, skip_frames=2)
