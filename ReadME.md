# Steak Timer GUI

A Python Tkinter app that helps you perfectly cook various steak types with adjustable thickness and doneness levels.  
It provides real-time countdown timers for each side, flip alerts, and rest alerts based on recommended cooking times and temperatures.

---

## Features

- Select steak type and doneness level  
- Adjustable steak thickness (in inches) with automatic time scaling  
- Displays cooking details: sear time, internal temperature (°F and °C), total cook time  
- Countdown timers for each side with flip and rest alerts  
- Easy to extend with more steak types and doneness data via JSON  

---

## Usage

1. Make sure you have Python 3 installed.  
2. Place `info.json` and the Python GUI script (e.g. `steak_cook_gui.py`) in the same folder.  
3. Run the script:  
   ```bash
   python steak_cook_gui.py