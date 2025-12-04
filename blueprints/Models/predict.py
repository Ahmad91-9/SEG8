import joblib
# If value is already numeric (encoded), return as int
try:
# If encoder has classes_ attribute
classes = list(encoder.classes_)
except Exception:
classes = None


if classes is not None:
value = str(value)
if value in classes:
return int(encoder.transform([value])[0])
else:
# unseen category: add simple fallback -> map to nearest index (e.g., 0)
return 0
else:
# fallback
return int(value)




def predict_crowd(holiday, weather, location_capacity, registrations,
ticket_price, day_of_week, month, event_type):
# Encode categories
weather_encoded = safe_transform(encoder_weather, weather)
event_encoded = safe_transform(encoder_event, event_type)


data = pd.DataFrame([[
int(holiday),
int(weather_encoded),
int(location_capacity),
int(registrations),
int(ticket_price),
int(day_of_week),
int(month),
int(event_encoded)
]], columns=[
"holiday",
"weather",
"location_capacity",
"registrations",
"ticket_price",
"day_of_week",
"month",
"event_type"
])


prediction = model.predict(data)[0]
return int(prediction)


# If run as script, run a quick self-test
if __name__ == '__main__':
sample = {
'holiday': 1,
'weather': 'sunny',
'location_capacity': 2000,
'registrations': 850,
'ticket_price': 300,
'day_of_week': 6,
'month': 11,
'event_type': 'tech_meetup'
}
print('Test prediction:', predict_crowd(**sample))