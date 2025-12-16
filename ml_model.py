def predict_weather_risk(temperature, humidity):
    """
    Predict weather risk level based on temperature and humidity
    """

    if temperature >= 40 or humidity >= 85:
        return "High Risk"
    elif temperature >= 30 or humidity >= 70:
        return "Medium Risk"
    else:
        return "Low Risk"
