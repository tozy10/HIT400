# Automated African Armyworm Monitoring & Early Warning System
 
An IoT and computer vision system that automatically detects and counts African armyworm moths in pheromone traps, assesses pest risk, and sends farmers early warnings with recommended control measures.
 
Final year project, Bachelor of Technology (Honours) in Computer Science, Harare Institute of Technology (2026). Awarded the **HIT Book Prize for the best design and innovation project**.
 
<!-- Add a photo of the trap/device and a screenshot of the dashboard here. These help a lot. -->
<!-- ![Trap and device](docs/images/device.jpg) -->
<!-- ![Dashboard](docs/images/dashboard.png) -->
 
---
 
## The problem
 
The African armyworm (*Spodoptera exempta*) is a highly destructive pest of cereal crops and pastures across Sub-Saharan Africa. Zimbabwe experienced significant outbreaks in 2024, causing crop losses in several districts.
 
Monitoring currently relies on people manually counting moths caught in pheromone traps. This is slow, labour-intensive and prone to human error, so outbreaks are often detected too late for farmers to act.
 
## The solution
 
This system automates trap monitoring:
 
1. **Capture**: an ESP32-CAM mounted on a pheromone trap photographs the trap at regular intervals.
2. **Preprocess**: each image is cleaned to reduce noise and increase contrast.
3. **Detect and count**: a computer vision model detects and counts the captured moths.
4. **Assess risk**: moth counts are analysed over time to estimate pest population levels and generate a real-time risk level.
5. **Warn**: farmers receive early warning notifications with recommended control measures.
 
## System architecture
 
```
Pheromone trap + ESP32-CAM
        │  images
        ▼
Image preprocessing (noise reduction, contrast enhancement)
        │
        ▼
Computer vision model (moth detection & counting)
        │  counts
        ▼
Backend API + database (storage, trend analysis, risk assessment)
        │
        ├──► Dashboard (trap data and risk levels)
        └──► Early warning notifications to farmers
```
 
## Tech stack
 
<!-- Replace the bracketed items with what you actually used, and delete any line that doesn't apply. -->
 
| Layer | Technology |
|---|---|
| Hardware | ESP32-CAM, pheromone trap |
| Image processing | [e.g. OpenCV] |
| Detection model | [e.g. YOLOv8 / TensorFlow] |
| Backend / API | [e.g. Python, Django] |
| Database | [e.g. PostgreSQL / SQLite] |
| Notifications | [e.g. SMS / email / push] |
| API testing | Postman |
 
## Key challenge: low-resolution images
 
Because of budget constraints, the system uses a low-cost, low-resolution ESP32-CAM. The raw images were often too poor for the model to detect moths reliably.
 
**Fix:** each image is preprocessed to reduce noise and increase contrast before it reaches the model, which makes the moths stand out from the trap background and improves detection.
 
<!-- If you have numbers, add them, e.g. "Detection accuracy improved from X% to Y%." -->
 
## Repository structure
 
<!-- Update this to match your actual folders. -->
 
```
HIT400/
├── firmware/        # ESP32-CAM code for image capture and upload
├── model/           # Training scripts, dataset notes, trained weights
├── backend/         # API, database models, risk assessment logic
├── dashboard/       # Web interface
└── docs/            # Report, diagrams, images
```
 
## Getting started
 
<!-- Replace these with the real commands for your project. -->
 
```bash
# Clone the repository
git clone https://github.com/tozy10/HIT400.git
cd HIT400
 
# Install backend dependencies
pip install -r requirements.txt
 
# Run the backend
[your run command, e.g. python manage.py runserver]
```
 
To flash the ESP32-CAM, open `firmware/` in the Arduino IDE (or PlatformIO), set your Wi-Fi credentials and server address, and upload.
 
## Testing
 
The API endpoints were tested with **Postman** to check that valid requests returned the correct responses and that invalid requests (missing fields, bad data) were handled with proper errors.
 
## Future improvements
 
- Higher-resolution cameras to improve detection accuracy
- Solar power for long-term deployment in remote fields
- Larger, more varied training dataset from multiple sites
- SMS alerts in local languages for farmers without smartphones
 
## Author
 
**Ernest Tadiwanashe Tsvangirai**
BTech (Hons) Computer Science, First Class – Harare Institute of Technology
GitHub: [tozy10](https://github.com/tozy10)
 
