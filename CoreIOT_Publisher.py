print("Hello Core IOT")
import paho.mqtt.client as mqttclient
import time
import json
import requests

BROKER_ADDRESS = "app.coreiot.io"
PORT = 1883

ACCESS_TOKEN = "s8GeJgBdlJBHxlWJJEGo"

def subscribed(client, userdata, mid, granted_qos):
    print("Subscribed...")


def recv_message(client, userdata, message):
    print("Received: ", message.payload.decode("utf-8"))
    # temp_data = {'value': True}
    try:
        jsonobj = json.loads(message.payload)
        if jsonobj['method'] == "setValue":
            temp_data['value'] = jsonobj['params']
            # TODO
            #client.publish('v1/devices/me/attributes', json.dumps(temp_data), 1)

    except:
        pass


def connected(client, usedata, flags, rc):
    if rc == 0:
        print("Connected successfully!!")
        client.subscribe('v1/devices/me/rpc/request/+')
    else:
        print("Connection is failed")


client = mqttclient.Client()
client.username_pw_set(ACCESS_TOKEN)

client.on_connect = connected
client.on_subscribe = subscribed
client.on_message = recv_message

client.connect(BROKER_ADDRESS, 1883)
client.loop_start()


# Hàm lấy dữ liệu từ API Open-Meteo (không cần API key)
def get_weather_data(latitude, longitude):
    """
    Lấy dữ liệu thời tiết từ Open-Meteo API
    latitude: Vĩ độ
    longitude: Kinh độ
    """
    try:
        url = f"https://api.open-meteo.com/v1/forecast?latitude={latitude}&longitude={longitude}&current=temperature_2m,relative_humidity_2m"
        response = requests.get(url, timeout=5)
        data = response.json()
        
        temperature = data['current']['temperature_2m']
        humidity = data['current']['relative_humidity_2m']
        
        return temperature, humidity
    except Exception as e:
        print(f"Error getting weather data: {e}")
        return None, None

#HCMUT
long = 106.65789107082472
lat = 10.772175109674038

#H6
#long = 106.80633605864662
#lat = 10.880018410410052

#VIN
#long = 106.83007174604106
#lat = 10.837974010439286


while True:
    # Lấy dữ liệu từ API (không cần API key)
    temp, humi = get_weather_data(lat, long)
    
    if temp is not None and humi is not None:
        light_intesity = 100  # Hoặc có thể lấy từ API khác
        
        collect_data = {'temperature': temp, 'humidity': humi,
                        'light': light_intesity,
                        'long': long, 'lat': lat}
        
        client.publish('v1/devices/me/telemetry', json.dumps(collect_data), 1)
        print("Send message", collect_data)
    else:
        print("Failed to get weather data, retrying...")
    
    time.sleep(300)  # Gửi mỗi 5 phút (tránh vượt limit API)