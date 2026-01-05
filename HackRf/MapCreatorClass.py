import os
import sqlite3
import folium
import pandas as pd
from dotenv import load_dotenv
from folium.plugins import HeatMap

load_dotenv('../.env')


class MapCreatorClass:
    def __init__(self):
        pass

    def fetch_filtered_signals_and_locations(self):
        conn = sqlite3.connect('../'+str(os.getenv('SAVE_SQL_PATH')))
        cursor = conn.cursor()

        # Execute the SQL query to join the tables
        query = '''
                SELECT 
                    RadioSignals.MHz, 
                    RadioSignals.dBm, 
                    Location.latitude, 
                    Location.longitude, 
                    Location.datetime
                FROM 
                    RadioSignals
                INNER JOIN 
                    Location 
                ON 
                    RadioSignals.location_id = Location.id
                '''
        cursor.execute(query)

        # Fetch all the results
        rows = cursor.fetchall()

        # Convert the results to a DataFrame
        df = pd.DataFrame(rows, columns=['frequency', 'power_dBm', 'latitude', 'longitude', 'datetime'])

        # Close the connection
        conn.close()

        return df

    def create_geo_box(self, data):
        max_lat = data['latitude'].max()
        min_lat = data['latitude'].min()
        max_lon = data['longitude'].max()
        min_lon = data['longitude'].min()

        geo_box = {
            'north': max_lat,
            'south': min_lat,
            'east': max_lon,
            'west': min_lon
        }
        return geo_box

    def create_map(self, geo_box, data=None):
        # Iterate through unique frequencies in the data
        for frequency in data['frequency'].unique():
            # Filter data for the current frequency
            filtered_data = data[data['frequency'] == frequency]

            # Create a map centered around the middle of the geo box
            center_lat = (geo_box['north'] + geo_box['south']) / 2
            center_lon = (geo_box['east'] + geo_box['west']) / 2
            m = folium.Map(location=[center_lat, center_lon], zoom_start=12)

            # Filter data within the geo box
            filtered_data = filtered_data[
                (filtered_data['latitude'] >= geo_box['south']) &
                (filtered_data['latitude'] <= geo_box['north']) &
                (filtered_data['longitude'] >= geo_box['west']) &
                (filtered_data['longitude'] <= geo_box['east'])
                ]

            # Create a list of coordinates for the heatmap
            heat_data = filtered_data[['latitude', 'longitude']].values.tolist()

            # Add heatmap overlay with high opacity
            HeatMap(heat_data, radius=15, blur=10, max_zoom=1, opacity=0.8).add_to(m)

            # Add markers with tooltips for each point
            for idx, row in filtered_data.iterrows():
                folium.Marker(
                    location=[row['latitude'], row['longitude']],
                    tooltip=f"Frequency: {row['frequency']} MHz"
                ).add_to(m)

            # Save the map to an HTML file with frequency and datetime in the filename
            datetime_str = filtered_data['datetime'].iloc[0].replace(':', '-')
            temp_html = f'../Results/Maps/heatmap_{frequency}MHz_{datetime_str}.html'
            m.save(temp_html)



# MapCreatorClass = MapCreatorClass()
# df = MapCreatorClass.fetch_filtered_signals_and_locations()
# geo_box = MapCreatorClass.create_geo_box(df)
# MapCreatorClass.create_map(geo_box,df)