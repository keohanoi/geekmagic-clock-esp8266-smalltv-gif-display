# SmallTV - ESP8266 GIF Display

A GIF animation player for ESP8266 with TFT display (240x240 pixels).

## Hardware
- ESP8266 (ESP-12E)
- 240x240 TFT Display (using TFT_eSPI library)
- Flash: 1MB available (94.3% used with current animation)

## Features
- Displays animated GIFs on 240x240 TFT screen
- Black & white dithered output using Floyd-Steinberg algorithm
- 12 frames animation (limited by flash capacity)
- 256-color grayscale palette converted to RGB565

## Converting GIFs

Use `convert_240_palette.py` to convert GIF files:

```bash
python3 convert_240_palette.py > src/gif_data.h
```

### Conversion Process
1. Loads GIF from `new_animation.gif`
2. Resizes each frame to 240x240 using LANCZOS interpolation
3. Converts to grayscale
4. Applies Floyd-Steinberg dithering for clean black & white output
5. Uses 3 out of every 4 frames (12 frames total) to fit in flash
6. Generates C header file with palette and frame data

### Flash Limitations
- 16 frames: Too large (>1MB flash)
- 12 frames: **94.3% flash usage** (works!)
- 8 frames: 72.2% flash usage (plenty of room)

Each frame is 57,600 bytes (240 × 240 pixels, 8-bit indexed color).

## Building & Uploading

```bash
# Build and upload to ESP8266
pio run -t upload

# Monitor serial output
screen /dev/cu.usbserial-10 115200
```

## Configuration

The GIF to convert is hardcoded in `convert_240_palette.py`:
```python
im = Image.open("/Users/mason/smalltv/new_animation.gif")
```

Frame skip pattern (12 frames from 16):
```python
if count % 4 != 3:  # Skip every 4th frame
```

## File Structure
- `src/main.cpp` - Main display code
- `src/gif_data.h` - Generated animation data (2.1MB source, compresses to ~306KB)
- `convert_240_palette.py` - GIF conversion script
- `platformio.ini` - PlatformIO configuration

## Display Settings
- Frame delay: 220ms (configurable via `DELAY` macro)
- Display size: 240×240 pixels
- Color format: RGB565
- Palette: 256 levels of gray (black to white)

## Notes
- Dithering preserves detail while keeping pure black/white output
- Higher contrast in original GIF = better results
- Maximum ~12-14 frames possible depending on complexity
- Floyd-Steinberg dithering creates natural-looking gradients
