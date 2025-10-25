#include <Arduino.h>
#include <TFT_eSPI.h>
#include <SPI.h>
#include "gif_data.h"

// Backlight pin
#define TFT_BL 5
#define SCREEN_WIDTH 240
#define SCREEN_HEIGHT 240

// Create display object
TFT_eSPI tft = TFT_eSPI();

byte currentFrame = 0;

// Use smaller line buffer instead of full frame (saves RAM!)
#define LINE_BUFFER_SIZE 240
uint16_t lineBuf[LINE_BUFFER_SIZE];

void displayFrame(byte frame) {
  // Calculate position to center the image
  int xOffset = (SCREEN_WIDTH - GIF_WIDTH) / 2;
  int yOffset = (SCREEN_HEIGHT - GIF_HEIGHT) / 2;

  // Stream line by line with optimized palette lookup
  tft.startWrite();
  tft.setAddrWindow(xOffset, yOffset, GIF_WIDTH, GIF_HEIGHT);

  for (int y = 0; y < GIF_HEIGHT; y++) {
    // Read one line from PROGMEM and convert palette index to RGB565
    for (int x = 0; x < GIF_WIDTH; x++) {
      uint32_t pixelIndex = y * GIF_WIDTH + x;
      byte paletteIndex = pgm_read_byte_near(&frameData[frame][pixelIndex]);
      lineBuf[x] = pgm_read_word_near(&palette[paletteIndex]);
    }

    // Write this line to display
    tft.pushPixels(lineBuf, GIF_WIDTH);
  }

  tft.endWrite();
}

void setup() {
  Serial.begin(115200);
  delay(100);
  Serial.println("SmallTV GIF Player Starting...");

  // Initialize display
  tft.init();
  tft.setRotation(0);

  // Set backlight
  pinMode(TFT_BL, OUTPUT);
  digitalWrite(TFT_BL, LOW); // LOW = backlight ON (inverted)

  tft.fillScreen(TFT_BLACK);

  Serial.printf("GIF loaded: %d frames, %dx%d, %dms delay\n",
                NUM_FRAMES, GIF_WIDTH, GIF_HEIGHT, DELAY);
}

void loop() {
  static unsigned long lastFrameTime = 0;
  unsigned long currentTime = millis();

  // Precise timing using millis() instead of delay()
  if (currentTime - lastFrameTime >= DELAY) {
    lastFrameTime = currentTime;

    displayFrame(currentFrame);

    currentFrame++;
    if (currentFrame >= NUM_FRAMES) {
      currentFrame = 0;
    }
  }

  // Small yield to prevent watchdog timeout
  yield();
}
