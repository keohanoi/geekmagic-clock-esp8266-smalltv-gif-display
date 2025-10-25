#!/usr/bin/env python3
from PIL import Image, ImageOps, ImageEnhance

def rgb_to_rgb565(r, g, b):
    return ((r & 0xF8) << 8) | ((g & 0xFC) << 3) | (b >> 3)

# Load GIF
im = Image.open("/Users/mason/smalltv/new_animation.gif")
frames = []
count = 0

# Get 3 out of every 4 frames (12 total from 16)
try:
    while True:
        if count % 4 != 3:  # Skip every 4th frame
            frame = im.convert('RGB').resize((240, 240), Image.LANCZOS)
            # Convert to grayscale with Floyd-Steinberg dithering for detail preservation
            frame = ImageOps.grayscale(frame)
            # Use dithering to convert to 1-bit black/white while preserving detail
            frame = frame.convert('1', dither=Image.FLOYDSTEINBERG)
            frame = frame.convert('RGB')
            frames.append(frame)
        count += 1
        im.seek(count)
except EOFError:
    pass

# Create a pure grayscale palette (0-255 mapped to black-white)
pal = []
for i in range(256):
    pal.extend([i, i, i])  # R=G=B for grayscale

# Create a reference image with this palette
quant = Image.new('P', (1, 1))
quant.putpalette(pal)

# Print header
print(f"// {len(frames)} frames, 240x240, 256 colors")
print(f"#define NUM_FRAMES {len(frames)}")
print(f"#define GIF_WIDTH 240")
print(f"#define GIF_HEIGHT 240")
print(f"#define DELAY {im.info.get('duration', 80) * 2}")
print()

# Print palette
print("const uint16_t palette[256] PROGMEM = {")
for i in range(256):
    r, g, b = pal[i*3], pal[i*3+1], pal[i*3+2]
    print(f"  0x{rgb_to_rgb565(r,g,b):04X},", end="")
    if (i+1) % 8 == 0:
        print()
print("};")
print()

# Print frames
print("const byte frameData[NUM_FRAMES][57600] PROGMEM = {")
for fi, frame in enumerate(frames):
    print(f"  {{ // Frame {fi}")
    fq = frame.quantize(palette=quant)
    pix = list(fq.getdata())
    for i, p in enumerate(pix):
        if i % 16 == 0:
            print("    ", end="")
        print(f"{p}", end="," if i < len(pix)-1 else "")
        if (i+1) % 16 == 0 and i < len(pix)-1:
            print()
    print()
    print("  }", end="," if fi < len(frames)-1 else "")
    print()
print("};")
