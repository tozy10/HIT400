# services.py
from django.core.mail import send_mail
from django.conf import settings
from .models import trapImage

def calculate_outbreak_risk():
    recent_records = trapImage.objects.order_by('-id')[:2]
    
    if len(recent_records) < 1:
        return {
            "risk_score": 0,
            "recommendation": "CALIBRATING",
            "summary": "System requires initial trap data to establish a baseline.",
            "detailed_reasoning": []
        }

    current = recent_records[0]
    previous = recent_records[1] if len(recent_records) > 1 else current

    # 1. Base Variables
    CRITICAL_COUNT = 50
    details = [] 
    risk_score = 0

    # 2. Analyze Population & Growth
    if current.count >= CRITICAL_COUNT:
        risk_score += 50
        details.append(f"Critical Population: Trap count ({current.count}) has exceeded the maximum safe threshold of {CRITICAL_COUNT} moths.")
    elif current.count >= (CRITICAL_COUNT * 0.7):
        risk_score += 30
        details.append(f"Elevated Population: Current count ({current.count}) is approaching critical levels. Vigilance is required.")
    else:
        details.append(f"Stable Population: Trap count ({current.count}) is well below the critical threshold.")

    if previous.count > 0:
        growth_rate = ((current.count - previous.count) / previous.count) * 100
        if growth_rate >= 50:
            risk_score += 20
            details.append(f"Rapid Surge: Population has spiked by {int(growth_rate)}% since the last reading, indicating an active breeding or migration event.")
        elif growth_rate < 0:
            details.append(f"Population Decline: Trap counts have decreased by {abs(int(growth_rate))}% compared to the previous reading.")
            
    # 3. Analyze Temperature & Humidity
    if current.temperature and current.humidity:
        if 24 <= current.temperature <= 30 and current.humidity >= 70:
            risk_score += 20
            details.append(f"Ideal Breeding Conditions: Current temperature ({current.temperature}°C) and high humidity ({current.humidity}%) create an optimal environment for rapid Armyworm mating and egg-laying.")
        elif current.temperature > 35 or current.temperature < 15:
            details.append(f"Inhibiting Climate: Current temperature ({current.temperature}°C) is outside the optimal breeding range, likely slowing population growth naturally.")
    else:
        details.append("Environmental Data Unavailable: Could not factor temperature and humidity into current risk assessment.")

    # 4. Analyze Wind (Migration Risk)
    if current.wind_speed:
        if current.wind_speed >= 6.0:
            risk_score += 10
            compass = "N" if (current.wind_direction < 45 or current.wind_direction > 315) else "E" if current.wind_direction < 135 else "S" if current.wind_direction < 225 else "W"
            details.append(f"Migration Threat: Sustained high winds ({current.wind_speed} m/s from the {compass}) significantly increase the risk of migratory moth swarms dropping into the area.")

    # 5. Cap the Risk Score and Determine the Final Output
    risk_score = min(100, risk_score)

    if risk_score >= 80:
        recommendation = "FEILD SCOUTING REQUIRED"
        summary = "Critical infestation parameters met. Immediate chemical or biological intervention is required to prevent severe crop damage."
    elif risk_score >= 50:
        recommendation = "PREPARE TO SCOUT"
        summary = "Warning indicators are elevated. Scout the physical fields immediately and prepare spraying equipment."
    else:
        recommendation = "MONITOR CLOSELY"
        summary = "Pest activity is within manageable limits. Continue standard automated monitoring."

    # --- NEW: TRIGGER EMAIL IF RISK IS HIGH ---
    # You can adjust the threshold here. Sending emails at 80+ makes sense.
    score=80
    if score >= 80: 
        _send_alert_email(risk_score, recommendation, summary, details)

    return {
        "risk_score": risk_score,
        "recommendation": recommendation,
        "summary": summary,
        "detailed_reasoning": details, 
        "metrics": {
            "count": current.count,
            "temp": current.temperature,
            "humidity": current.humidity,
            "wind": current.wind_speed
        }
    }

def _send_alert_email(risk_score, recommendation, summary, details):
    """
    Private helper function to format and send the alert email.
    """
    subject = f"URGENT: Fall Armyworm Alert - {recommendation}"
    
    # Format the details array into a bulleted list string
    details_str = "\n- ".join(details)
    
    message = f"""
    AUTOMATED PEST ALERT
    ====================
    Outbreak Risk Score: 100/100
    Recommendation: {recommendation}
    
    Summary: 
    {summary}
    
    Detailed Reasoning:
    - {details_str}
    
    Please check the dashboard for more details.
    """
    
    # List of emails to notify (e.g., farm manager, agronomist)
    recipient_list = ['ernesttozy@gmail.com'] 

    try:
        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=recipient_list,
            fail_silently=False, 
        )
        print("sent")
    except Exception as e:
        # In a production environment, use the logging module instead of print
        print(f"Email failed to send: {e}")