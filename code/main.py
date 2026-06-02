import RPi.GPIO as GPIO
import time

GPIO.setmode(GPIO.BCM)

# HC-SR04 ultrasonic sensor
TRIG = 23      # HC-SR04 TRIG pin -> Raspberry Pi GPIO 23
ECHO = 24      # HC-SR04 ECHO pin -> Raspberry Pi GPIO 24 (use level shifting!)
 
# Button
BUTTON = 17    # Button signal pin -> Raspberry Pi GPIO 17

# LEDs
LED1 = 27      # LED1 -> Raspberry Pi GPIO 27
LED2 = 22      # LED2 -> Raspberry Pi GPIO 22

GPIO.setup(TRIG, GPIO.OUT)
GPIO.setup(ECHO, GPIO.IN)
GPIO.setup(BUTTON, GPIO.IN, pull_up_down=GPIO.PUD_DOWN)

GPIO.setup(LED1, GPIO.OUT)
GPIO.setup(LED2, GPIO.OUT)

GPIO.output(TRIG, False)
GPIO.output(LED1, False)
GPIO.output(LED2, False)

time.sleep(2)

armed = False

def get_distance_cm():
    GPIO.output(TRIG, True)
    time.sleep(0.00001)
    GPIO.output(TRIG, False)

    start_time = time.time()
    stop_time = time.time()

    timeout = time.time() + 0.05
    while GPIO.input(ECHO) == 0 and time.time() < timeout:
        start_time = time.time()

    timeout = time.time() + 0.05
    while GPIO.input(ECHO) == 1 and time.time() < timeout:
        stop_time = time.time()

    elapsed = stop_time - start_time
    distance = (elapsed * 34300) / 2
    return distance

try:
    while True:
        distance = get_distance_cm()
        print(f"Distance: {distance:.2f} cm")

        # If something is detected nearby, arm the button
        if distance < 40:
            armed = True
        else:
            armed = False
            GPIO.output(LED1, False)
            GPIO.output(LED2, False)

        # If object is very close, turn on LED2 automatically
        if armed:
            if distance < 10:
                GPIO.output(LED2, True)   # very close LED
            else:
                GPIO.output(LED2, False)

            # Button can only turn on LED1 after something is detected
            if GPIO.input(BUTTON) == GPIO.HIGH:
                GPIO.output(LED1, True)   # button-controlled LED
            else:
                GPIO.output(LED1, False)

        time.sleep(0.1)

except KeyboardInterrupt:
    GPIO.cleanup()
