import sqlite3
import os
import pandas as pd
import logging
import time
from dotenv import load_dotenv
load_dotenv('../.env')
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('../app.log'),
        logging.StreamHandler()
    ]
)
class ResultHandlerClass:


    def __init__(self):
        self.resultAllRaw = None
        self.resultAllDf = None
        self.resultPeakDF = None
        self.logger = logging.getLogger(self.__class__.__name__)

    def fetch_all_data_in_db(self):
        # Path to the SQLite database

        # Connect to the SQLite database
        conn = sqlite3.connect('../'+str(os.getenv('SAVE_SQL_PATH')))

        # Fetch the list of tables
        query = "SELECT name FROM sqlite_master WHERE type='table';"
        tables = pd.read_sql_query(query, conn)
        all_data = []
        # Iterate over each table and read the data into a DataFrame
        for table_name in tables['name']:
            # Read the table data into a DataFrame
            quoted_table_name = f'"{table_name}"'
            df = pd.read_sql_query(f"SELECT * FROM {quoted_table_name}", conn)

            # Parse the table name (example: split by underscores)
            try:
                parsed_name = table_name.split('_')
                lat = float('.'.join(parsed_name[1:3]))
                lon = float('.'.join(parsed_name[3:5]))
                date = parsed_name[5]
                all_data.append([lat, lon, date])
            except Exception as e:
                self.logger.error(f"Error: {e}")

            try:
                data = self.filtering_df(df)
            except Exception as e:
                self.logger.error(f"Error: {e}")
            finaldf = pd.DataFrame(data, columns=['MHz', 'dBm'])
            highestPower = self.filter_highest_power(finaldf)
            location_date = pd.DataFrame(all_data, columns=['latitude', 'longitude', 'datetime'])
            self.save_filtered_dataframes_to_db(location_date,highestPower)
            time.sleep(10)

        conn.close()

    def save_df_to_db(self, dataframe, latitude, longitude,datetime):
        try:
            conn = sqlite3.connect(str(os.getenv('SAVE_SQL_PATH')))
            table_name = f"data_{latitude}_{longitude}_{datetime}".replace('.', '_').replace(':', '_').replace(' ', '_')
            dataframe.to_sql(table_name, conn, if_exists='replace', index=False)
            conn.close()
        except Exception as e:
            self.logger.error(f"Error saving data to CSV: {e}")

    def save_df_to_csv(self, dataframe, latitude, longitude,datetime):
        try:
            filename = f"data_{latitude}_{longitude}_{datetime}".replace('.', '_').replace(':', '_').replace(' ',
                                                                                                             '_') + ".csv"
            dataframe.to_csv(filename, index=False)
            self.logger.info(f"Data saved to CSV file {filename} successfully.")
        except Exception as e:
            self.logger.error(f"Error saving data to CSV: {e}")

    def filtering_df(self, df):
        start_column = 'dBm_0'
        start_index = df.columns.get_loc(start_column)
        count_freq = 0
        data = []
        for col in df.columns[start_index:]:
            sorted_df = df.sort_values(by=["Hz Low", col], ascending=True)

            print(f"DataFrame sorted by column {col}:")
            dfHead = sorted_df.loc[:, ['Hz Low', col]]
            for row in dfHead.iterrows():
                mhz = (int(row[1]['Hz Low']) / 1e6) + count_freq
                data.append([mhz, row[1][col]])
            count_freq += 1
        return data

    def filter_highest_power(self, dataframe):
        # Convert 'dBm' column to numeric values
        dataframe['dBm'] = pd.to_numeric(dataframe['dBm'], errors='coerce')

        # Filter the DataFrame to include only rows where 'dBm' is greater than -60
        filtered_df = dataframe[dataframe['dBm'] > -60.0]

        return filtered_df

    def save_filtered_dataframes_to_db(self, location_df, radio_signals_df):
        conn = sqlite3.connect(str(os.getenv('SAVE_SQL_PATH')))
        cursor = conn.cursor()
        # Insert data into the Location table
        try:
            for index, row in location_df.iterrows():
                cursor.execute('''
                            INSERT INTO Location (latitude, longitude, datetime)
                            VALUES (?, ?, ?)
                        ''', (row['latitude'], row['longitude'], row['datetime']))
                location_id = cursor.lastrowid

                # Insert data into the RadioSignals table using the foreign key
                for _, signal_row in radio_signals_df.iterrows():
                    cursor.execute('''
                                INSERT INTO RadioSignals (MHz, dBm, location_id)
                                VALUES (?, ?, ?)
                            ''', (signal_row['MHz'], signal_row['dBm'], location_id))

            # Commit the changes and close the connection
            conn.commit()
        except Exception as e:
            self.logger.error(f"Error saving filtered data to the database table location/signals: {e}")
        conn.close()
