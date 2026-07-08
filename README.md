# AI-IoT Integrated Visual Assistance Eyewear

An AI and IoT-based wearable assistive device that helps visually impaired users perceive their surroundings through real-time object detection, an auto-orienting OLED display, and audio feedback.

## Overview

Visually impaired individuals typically rely on canes, guide dogs, or human assistance to navigate. This project builds a smart eyewear prototype that mimics AI-powered smartphone vision features — detecting objects and obstacles in real time and communicating them to the user through both an on-lens display and voice/audio output, all without requiring manual operation.

## Objectives

- Detect and recognize surrounding objects in real time using AI-based computer vision
- Automatically orient an OLED display toward the user's line of sight via a servo-controlled mechanism whenever an object is detected
- Provide instant audio feedback by converting detected object information into speech

## How It Works

1. A camera mounted on the eyewear frame captures a live video feed of the surroundings.
2. The video is processed on a laptop using a **YOLO**-based object detection model, which identifies objects and extracts their labels in real time.
3. Detected object data is sent from the laptop to a microcontroller (**ESP32/Arduino**).
4. The microcontroller drives a **servo motor** that rotates the OLED display into the user's field of view whenever an object is detected.
5. The OLED shows the object's name; a wireless system simultaneously delivers a spoken audio alert.
6. After a short delay, the servo returns the OLED to its original hidden position — minimizing obstruction to normal vision when no alert is needed.
7. The system can be configured to identify only the objects/obstacle categories selected by the user, rather than reporting everything in view.

## System Architecture

```
User Input (voice / button control)
        ↓
Camera & Sensors (image + distance capture)
        ↓
Processing Unit (AI model + microcontroller)
        ↓
   ┌────────────────────┬────────────────────┐
Object Recognition (AI)      Distance Measurement
   └────────────────────┴────────────────────┘
        ↓
Decision & Alert System (identify object + assess risk)
        ↓
   ┌────────────────────┬────────────────────┐
  Audio Output (voice)      Display Output (OLED / HUD)
   └────────────────────┴────────────────────┘
        ↓
IoT / Cloud Connectivity (data sync, updates)
        ↓
Power Supply (battery)
```

## Hardware & Tech Stack

- **Object detection:** YOLO (You Only Look Once)
- **Compute:** Laptop (runs the vision model)
- **Microcontroller:** ESP32 / Arduino
- **Actuation:** Servo motor (orients OLED display)
- **Display:** OLED (shows detected object name)
- **Output:** Audio/voice alert module (wireless)
- **Enclosure:** Custom 3D-printed frame housing the camera, OLED display, and servo motor in a compact wearable form
- **Power:** Regulated power supply / battery

## Results

- Achieved real-time object detection with good accuracy
- Detected object data transmitted quickly from laptop to microcontroller
- Servo motor responds instantly to bring the display into view
- OLED clearly displays object names when triggered
- System operates smoothly with minimal delay and good user comfort

## Performance Analysis

| Aspect | Observation |
|---|---|
| Detection Accuracy | Good accuracy identifying common objects; varies with lighting conditions |
| Response Time | Minimal delay between detection and OLED activation — near real-time |
| Servo Performance | Quick, reliable movement with accurate positioning |
| Display Clarity | Object names are clear and easily readable when activated |
| System Reliability | Stable laptop–microcontroller communication, no major interruptions |
| User Comfort | Retractable display and lightweight design keep usage non-intrusive |

## Future Improvements

- Move inference on-device (edge computing) to remove dependency on a laptop
- Add GPS integration for outdoor navigation assistance
- Expand to haptic feedback for obstacle types/urgency
- Battery and power optimization for longer wearable use



---

*A demo screenshot/video of the eyewear prototype and the OLED display in action would strengthen this repo significantly — this is a hardware-facing project, and visuals matter a lot for it.*
