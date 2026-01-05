import gpsd
import asyncio
from datetime import datetime
from pyproj import Geod

class GPSClass:

    def __init__(self):
        gpsd.connect()

    # Connect to the local gpsd

    # Get GPS data
    @staticmethod
    async def get_current_position():
        while True:
            packet = gpsd.get_current()
            if packet.lat != 0 and packet.lon != 0:
                return packet
            print("Invalid GPS data, retrying...")
            await asyncio.sleep(2)


    @staticmethod
    def convert_gps_time_format(time_str):
        dt = datetime.strptime(time_str, '%Y-%m-%dT%H:%M:%S.%fZ')
        readable_date = dt.strftime('%Y-%m-%d %H:%M:%S')
        return readable_date

    @staticmethod
    def calculate_distance(lat1, lon1, lat2, lon2):
        geod = Geod(ellps='WGS84')
        if lat2 != 0.0:
            _, _, distance = geod.inv(round(lon1,5), round(lat1,5), round(lon2,5), round(lat2,5))
            return distance

async def main():
    gps = GPSClass()
    pos = await gps.get_current_position()
    print("latitude: ", str(pos.lat) + " " + "longitude: ", str(pos.lon))
    print("Time: ", gps.convert_gps_time_format(str(pos.time)))
    print("Altitude: ", str(pos.alt))
    distance = gps.calculate_distance(pos.lat, pos.lon, 52.84989, 10.29450)
    print(distance)

# Run the main function
asyncio.run(main())