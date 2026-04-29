#include "esp_camera.h"
#include <WiFi.h>
#include <HTTPClient.h>

// ====== SETTINGS ======
const char* ssid = "BM";
const char* password = "C$5wN2sG7o";
const char* apiUrl = "http://irrelievable-unmeditated-leontine.ngrok-free.dev/api/upload/";

// ====== PINS (AI Thinker ESP32-CAM) ======
#define PWDN_GPIO_NUM     32
#define RESET_GPIO_NUM    -1
#define XCLK_GPIO_NUM      0
#define SIOD_GPIO_NUM     26
#define SIOC_GPIO_NUM     27
#define Y9_GPIO_NUM       35
#define Y8_GPIO_NUM       34
#define Y7_GPIO_NUM       39
#define Y6_GPIO_NUM       36
#define Y5_GPIO_NUM       21
#define Y4_GPIO_NUM       19
#define Y3_GPIO_NUM       18
#define Y2_GPIO_NUM        5
#define VSYNC_GPIO_NUM    25
#define HREF_GPIO_NUM     23
#define PCLK_GPIO_NUM     22
#define LED_PIN            4

void setup() {
  Serial.begin(115200);
  pinMode(LED_PIN, OUTPUT);
  digitalWrite(LED_PIN, LOW);

  camera_config_t config;
  config.ledc_channel = LEDC_CHANNEL_0;
  config.ledc_timer = LEDC_TIMER_0;
  config.pin_d0 = Y2_GPIO_NUM;
  config.pin_d1 = Y3_GPIO_NUM;
  config.pin_d2 = Y4_GPIO_NUM;
  config.pin_d3 = Y5_GPIO_NUM;
  config.pin_d4 = Y6_GPIO_NUM;
  config.pin_d5 = Y7_GPIO_NUM;
  config.pin_d6 = Y8_GPIO_NUM;
  config.pin_d7 = Y9_GPIO_NUM;
  config.pin_xclk = XCLK_GPIO_NUM;
  config.pin_pclk = PCLK_GPIO_NUM;
  config.pin_vsync = VSYNC_GPIO_NUM;
  config.pin_href = HREF_GPIO_NUM;
  config.pin_sccb_sda = SIOD_GPIO_NUM;
  config.pin_sccb_scl = SIOC_GPIO_NUM;
  config.pin_pwdn = PWDN_GPIO_NUM;
  config.pin_reset = RESET_GPIO_NUM;
  config.xclk_freq_hz = 20000000;
  config.pixel_format = PIXFORMAT_JPEG;
  config.frame_size = FRAMESIZE_SVGA;
  config.jpeg_quality = 12;
  config.fb_count = 1;

  if (esp_camera_init(&config) != ESP_OK) {
    Serial.println("Camera init failed");
    return;
  }

  // Improve auto-exposure behavior
  sensor_t * s = esp_camera_sensor_get();
  s->set_exposure_ctrl(s, 1);
  s->set_aec2(s, 1);
  s->set_gain_ctrl(s, 1);

  WiFi.begin(ssid, password);
  Serial.print("Connecting WiFi");
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println("\nWiFi Connected");
}

void loop() {

  // ===== LED ON BEFORE CAPTURE =====
  digitalWrite(LED_PIN, HIGH);
  delay(350); // allow exposure to stabilize

  // ===== THROW AWAY FIRST FRAME (stabilizes lighting) =====
  camera_fb_t* temp = esp_camera_fb_get();
  if (temp) esp_camera_fb_return(temp);

  // ===== REAL CAPTURE =====
  camera_fb_t* fb = esp_camera_fb_get();

  // Keep LED on slightly after capture
  delay(150);
  digitalWrite(LED_PIN, LOW);

  if (!fb) {
    Serial.println("Capture failed");
    delay(2000);
    return;
  }

  if (WiFi.status() == WL_CONNECTED) {
    HTTPClient http;

    String boundary = "----esp32cam";
    String head =
      "--" + boundary + "\r\n"
      "Content-Disposition: form-data; name=\"image\"; filename=\"cam.jpg\"\r\n"
      "Content-Type: image/jpeg\r\n\r\n";

    String tail = "\r\n--" + boundary + "--\r\n";

    uint32_t totalLen = head.length() + fb->len + tail.length();

    uint8_t *buffer = (uint8_t *)ps_malloc(totalLen);
    if (!buffer) buffer = (uint8_t *)malloc(totalLen);

    if (buffer) {
      memcpy(buffer, head.c_str(), head.length());
      memcpy(buffer + head.length(), fb->buf, fb->len);
      memcpy(buffer + head.length() + fb->len, tail.c_str(), tail.length());

      http.begin(apiUrl);
      http.addHeader("Content-Type", "multipart/form-data; boundary=" + boundary);
      http.addHeader("ngrok-skip-browser-warning", "true");

      int res = http.POST(buffer, totalLen);
      Serial.printf("Response: %d\n", res);

      if (res > 0) {
        Serial.println(http.getString());
      }

      free(buffer);
      http.end();
    } else {
      Serial.println("Out of memory");
    }
  }

  esp_camera_fb_return(fb);

  // ===== WAIT BEFORE NEXT CAPTURE =====
  delay(5000);
}
