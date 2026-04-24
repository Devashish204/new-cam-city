const int ledPin = 13;

void setup() {
  Serial.begin(9600);
  pinMode(ledPin, OUTPUT);
}

void loop() {
  if (Serial.available() > 0) {
    // Read incoming data from Python
    char receivedChar = Serial.read();

    // Blink LED based on received value
    if (receivedChar == '0') {
       // Case when motion is not detected from video feed turn on led
      digitalWrite(ledPin, LOW);  // Turn LED off
    } else if (receivedChar == '1') {
        // Case when motion is detected from video feed turn on led
      digitalWrite(ledPin, HIGH);
    }
  }
}
