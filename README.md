AI-IoT Integrated Visual Assistance Eyewear

An AI and IoT-based wearable assistive device that helps visually impaired users perceive their surroundings through Overview

Visually impaired individuals typically rely on canes, guide dogs, or human assistance to navigate. This project builds a smart eyewear prototype that mimics AI-powered smartphone vision features — detecting objects and obstacles in real time and communicating them to the user through both an on-lens display and voice/audio output, all without requiring manual operation.

Objectives


Detect and recognize surrounding objects in real time using AI-based computer vision
Automatically orient an OLED display toward the user's line of sight via a servo-controlled mechanism whenever an object is detected
Provide instant audio feedback by converting detected object information into speech


How It Works


A camera mounted on the eyewear frame captures a live video feed of the surroundings.
The video is processed on a laptop using a YOLO-based object detection model, which identifies objects and extracts their labels in real time.
Detected object data is sent from the laptop to a microcontroller (ESP32/Arduino).
The microcontroller drives a servo motor that rotates the OLED display into the user's field of view whenever an object is detected.
The OLED shows the object's name; a wireless system simultaneously delivers a spoken audio alert.
After a short delay, the servo returns the OLED to its original hidden position — minimizing obstruction to normal vision when no alert is needed.
The system can be configured to identify only the objects/obstacle categories selected by the user, rather than reporting everything in view.



Hardware & Tech Stack


Object detection: YOLO (You Only Look Once)
Compute: Laptop (runs the vision model)
Microcontroller: ESP32 / Arduino
Actuation: Servo motor (orients OLED display)
Display: OLED (shows detected object name)
Output: Audio/voice alert module (wireless)
Enclosure: Custom 3D-printed frame housing the camera, OLED display, and servo motor in a compact wearable form
Power: Regulated power supply / battery


Results


Achieved real-time object detection with good accuracy
Detected object data transmitted quickly from laptop to microcontroller
Servo motor responds instantly to bring the display into view
OLED clearly displays object names when triggered
System operates smoothly with minimal delay and good user comfort


