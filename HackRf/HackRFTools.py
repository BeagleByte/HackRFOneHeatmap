import os
import subprocess
import time
import pandas as pd
from dotenv import load_dotenv
from HackRf.ResultHandlerClass import ResultHandlerClass
from HackRf.GPS.GPSClass import GPSClass
import logging
import asyncio
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('app.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)
load_dotenv('.env')

class HackRFTools:

    def __init__(self):
        self.results = ResultHandlerClass()
        self.logger = logging.getLogger(self.__class__.__name__)
        self.gps = GPSClass()

    def run_scan(self):
        start_time = time.time()

        rangef = os.getenv('FREQUENCY_RANGE')
        try:
            self.logger.info("Starting hackrf_sweep scan")
            # Run hackrf_sweep command
            result = subprocess.run(['hackrf_sweep', '-f', rangef,'-l','30','-g','10','-N','1000'], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            end_time = time.time()
            # Check if the command was successful
            if result.returncode != 0:
                self.logger.error(f"Error: {result.stderr}")
            else:
                # Parse the output
                df = self.proceed_raw_data_from_sweep(result)
                #Save the data to the database and csv file
                self.save_scan_results_as_df(df)

                # Calculate the execution time
                execution_time = end_time - start_time

                self.logger.info(f"Execution time: {execution_time:.6f} seconds")
                data = self.results.filtering_df(df)
                finaldf = pd.DataFrame(data, columns=['MHz', 'dBm'])
                highestPower = self.results.filter_highest_power(finaldf)
                position = asyncio.run(self.gps.get_current_position())
                dt = datetime.strptime(position.time, '%Y-%m-%dT%H:%M:%S.%fZ')
                formatted_date_time = dt.strftime('%Y-%m-%d-%H-%M-%S')
                location = [position.lat, position.lon, formatted_date_time]
                dfloc = pd.DataFrame([location], columns=['latitude', 'longitude', 'datetime'])
                self.results.save_filtered_dataframes_to_db(dfloc,highestPower)
                return highestPower
        except Exception as e:
            self.logger.error(f"Error: {e}")
            return None

    def proceed_raw_data_from_sweep(self, result):
        data = []
        for line in result.stdout.splitlines():
            if line.startswith('#'):
                continue
            parts = line.split(',')
            data.append(parts)
        # Create DataFrame
        columns = ['Date', 'Time', 'Hz Low', 'Hz High', 'Hz bin width', 'Nm Samples', 'dBm_0', 'dBm_1', 'dBm_2',
                   'dBm_3', 'dBm_4']
        df = pd.DataFrame(data, columns=columns)
        return df

    def save_scan_results_as_df(self, df):
        try:
            position = asyncio.run(self.gps.get_current_position())
            dt = datetime.strptime(position.time, '%Y-%m-%dT%H:%M:%S.%fZ')
            formatted_date_time =  dt.strftime('%Y-%m-%d-%H-%M-%S')
            self.results.save_df_to_csv(df, position.lat, position.lon, formatted_date_time)
            self.results.save_df_to_db(df, position.lat, position.lon, formatted_date_time)
        except Exception as e:
            self.logger.error(f"Error: {e}")