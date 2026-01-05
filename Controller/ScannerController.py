import asyncio
import os
from dotenv import load_dotenv
from Model.ScanModel import ScanModel
from pydub import AudioSegment
from pydub.playback import play
from View.GUI import GUI
from HackRf.HackRFTools import HackRFTools
from HackRf.MapCreatorClass import MapCreatorClass
import folium
import logging

load_dotenv('.env')
logging.getLogger('pydub.converter').setLevel(logging.ERROR)

class ScannerController:
    def __init__(self, root):
        self.model = ScanModel()
        self.view = GUI(root)
        self.hackRfTools = HackRFTools()
        self.view.set_start_button_command(self.start_sweep)
        self.view.set_check_button_command(lambda: asyncio.run(self.check_last_position()))
        self.view.set_create_map_button_command(lambda: self.create_map())
        asyncio.run(self.labeling_gps_coordinates())
        asyncio.run(self.check_last_position())

    async def labeling_gps_coordinates(self):
        pos = await self.model.get_current_position()
        self.view.update_lat_lon(pos.lat, pos.lon)
        self.view.update_altitude(pos.alt)
        self.model.update_last_position(pos.lat, pos.lon)

    async def check_last_position(self):
        pos = await self.model.get_current_position()
        distance = self.model.calculate_distance(pos.lat, pos.lon)
        await asyncio.sleep(2)
        if distance > float(os.getenv('GEO_FENCE_DISTANCE')):
            self.model.update_last_position(pos.lat, pos.lon)
        self.view.update_distance(distance)
        print(distance)
        self.view.root.after(6000, self.check_last_position)


    def start_sweep(self):
        self.view.update_status("Scanning...")
        self.play_start()
        asyncio.run(self.labeling_gps_coordinates())
        df = self.hackRfTools.run_scan()
        # filtered df for quick review of highest power found
        self.view.root.after(1000, self.finish_scan(df))

    def finish_scan(self,dataframe):
        self.view.update_status("Finished")
        self.view.update_chart(dataframe)
        self.play_end()

    @staticmethod
    def play_start():
        audio = AudioSegment.from_mp3(os.getenv('START_SOUND_PATH'))
        play(audio)

    @staticmethod
    def play_end():
        audio = AudioSegment.from_mp3(os.getenv('FINISH_SOUND_PATH'))
        play(audio)

    def update_table(self,df):
        self.view.root.update_chart(df)


    def create_map(self):
        map_creator = MapCreatorClass()
        map_center = [self.model.last_position['lat'], self.model.last_position['lon']]
        folium_map = folium.Map(location=map_center, zoom_start=13)
        folium.Marker(map_center, popup="Current Position").add_to(folium_map)
        # Save the map as an HTML string
        map_html = folium_map._repr_html_()
        # Display the map in the Tkinter application
        self.view.display_map(map_html)

