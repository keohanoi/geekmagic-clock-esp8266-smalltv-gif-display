#!/usr/bin/env python3
from PIL import Image

def rgb_to_rgb565(r, g, b):
    """Convert RGB888 to RGB565"""
    return ((r & 0xF8) << 8) | ((g & 0xFC) << 3) | (b >> 3)

def convert_gif(filename, width=240, height=240, skip_frames=2):
    im = Image.open(filename)
    frames = []
    frame_count = 0

    # Extract all frames
    try:
        while True:
            if frame_count % skip_frames == 0:  # Only keep every Nth frame
                frame = im.convert('RGB')
                frame = frame.resize((width, height), Image.LANCZOS)
                frames.append(frame)
            frame_count += 1
            im.seek(im.tell() + 1)
    except EOFError:
        pass

    pixels_per_frame = width * height

    print(f"// GIF: {len(frames)} frames (from {frame_count} original), {width}x{height}, FULL RGB565 COLOR")
    print(f"#define NUM_FRAMES {len(frames)}")
    print(f"#define GIF_WIDTH {width}")
    print(f"#define GIF_HEIGHT {height}")
    print(f"#define DELAY {im.info.get('duration', 50) * skip_frames}")  # Adjust delay
    print()

    # Output frame data directly as RGB565
    print(f"const uint16_t frameData[NUM_FRAMES][{pixels_per_frame}] PROGMEM = {{")
    for frame_idx, frame in enumerate(frames):
        print(f"  {{ // Frame {frame_idx}")
        pixels = list(frame.getdata())

        for i, (r, g, b) in enumerate(pixels):
            if i % 8 == 0:
                print("    ", end="")
            rgb565 = rgb_to_rgb565(r, g, b)
            print(f"0x{rgb565:04X}", end="")
            if i < len(pixels) - 1:
                print(",", end="")
            if (i + 1) % 8 == 0 and i < len(pixels) - 1:
                print()
        print()
        print("  }", end="")
        if frame_idx < len(frames) - 1:
            print(",")
        else:
            print()
    print("};")

if __name__ == "__main__":
    convert_gif("/Users/mason/smalltv/new_animation.gif", 80, 80, skip_frames=1)
