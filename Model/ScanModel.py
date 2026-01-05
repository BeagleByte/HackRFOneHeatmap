from HackRf.GPS.GPSClass import GPSClass

class ScanModel:
    def __init__(self):
        self.last_lat = 0.0
        self.last_lon = 0.0
        self.gps = GPSClass()

    async def get_current_position(self):
        return await self.gps.get_current_position()

    def calculate_distance(self, lat, lon):
        return self.gps.calculate_distance(lat, lon, self.last_lat, self.last_lon)

    def update_last_position(self, lat, lon):
        self.last_lat = lat
        self.last_lon = lon