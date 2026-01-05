import logging
from tkinter import ttk
import tkinter as tk
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np
import folium
from tkhtmlview import HTMLLabel

class GUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Frequency-Scanner")
        self.root.geometry("480x300")
        self.root.configure(bg='Dark slate gray')

        self.notebook = ttk.Notebook(root)
        self.notebook.pack(expand=True, fill='both')

        self.tab1 = ttk.Frame(self.notebook)
        self.tab2 = ttk.Frame(self.notebook)
        self.tab3 = ttk.Frame(self.notebook)

        self.notebook.add(self.tab1, text='Scanning')
        self.notebook.add(self.tab2, text='Highest Frequencies')
        self.notebook.add(self.tab3, text='Results')

        self.lat_label = ttk.Label(self.tab1, text="Latitude: ", background='Dark slate gray', foreground='DarkGoldenrod1', font=("Arial", 10))
        self.lat_label.grid(row=0, column=0, padx=10, pady=10, sticky="W")

        self.lat_value = ttk.Label(self.tab1, text="N/A", background='Dark slate gray', foreground='DarkGoldenrod1', font=("Arial", 10))
        self.lat_value.grid(row=1, column=0, padx=10, pady=10, sticky="W")

        self.lon_label = ttk.Label(self.tab1, text="Longitude: ", background='Dark slate gray', foreground='DarkGoldenrod1', font=("Arial", 10))
        self.lon_label.grid(row=0, column=1, padx=10, pady=10, sticky="W")

        self.lon_value = ttk.Label(self.tab1, text="N/A", background='Dark slate gray', foreground='DarkGoldenrod1', font=("Arial", 10))
        self.lon_value.grid(row=1, column=1, padx=10, pady=10, sticky="W")

        self.altitude_label = ttk.Label(self.tab1, text="Altitude: ", background='Dark slate gray', foreground='DarkGoldenrod1', font=("Arial", 10))
        self.altitude_label.grid(row=0, column=2, padx=10, pady=10, sticky="W")

        self.altitude_value = ttk.Label(self.tab1, text="N/A", background='Dark slate gray', foreground='DarkGoldenrod1', font=("Arial", 10))
        self.altitude_value.grid(row=1, column=2, padx=10, pady=10, sticky="W")

        self.status_label = ttk.Label(self.tab1, text="Wait for start ...", background='Dark slate gray', foreground='DarkGoldenrod1', font=("Arial", 14))
        self.status_label.grid(row=5, column=2, padx=10, pady=10, sticky="W")

        self.start_button = ttk.Button(self.tab1, text="Start Sweep")
        self.start_button.grid(row=5, column=0, padx=10, pady=10, sticky="W")

        self.check_button = ttk.Button(self.tab1, text="Check last position")
        self.check_button.grid(row=6, column=0, padx=10, pady=10, sticky="W")

        self.distance_value = ttk.Label(self.tab1, text="N/A", background='Dark slate gray', foreground='DarkGoldenrod1', font=("Arial", 10))
        self.distance_value.grid(row=6, column=2, padx=10, pady=10, sticky="W")

        self.create_map_button = ttk.Button(self.tab3, text="Create Map")
        self.create_map_button.grid(row=0, column=0, padx=10, pady=10, sticky="W")

        # Create a Figure for the line chart
        self.figure = Figure(figsize=(5, 4), dpi=100)
        self.ax = self.figure.add_subplot(111)
        self.ax.set_title('Frequency vs Power')
        self.ax.set_xlabel('Frequency (MHz)')
        self.ax.set_ylabel('Power (dBm)')

        # Create a canvas to display the figure
        self.canvas = FigureCanvasTkAgg(self.figure, master=self.tab2)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        # Create a frame for the Folium map
        self.map_frame = ttk.Frame(self.tab3)
        self.map_frame.grid(row=1, column=0, padx=10, pady=10, sticky="W")

    def set_start_button_command(self, command):
        self.start_button.config(command=command)

    def set_check_button_command(self, command):
        self.check_button.config(command=command)

    def set_create_map_button_command(self, command):
        self.create_map_button.config(command=command)

    def update_lat_lon(self, lat, lon):
        self.lat_value.config(text=f"{lat}")
        self.lon_value.config(text=f"{lon}")

    def update_altitude(self, alt):
        self.altitude_value.config(text=f"{alt}")

    def update_status(self, status):
        self.status_label.config(text=status)

    def update_distance(self, distance):
        self.distance_value.config(text=f"{distance}")

    def update_chart(self, dataframe):
        # Update the line chart with new data
        try:
            self.ax.clear()
            self.ax.scatter(dataframe['MHz'], dataframe['dBm'])
            self.ax.set_title('Frequency vs Power')
            self.ax.set_xlabel('Frequency (MHz)')
            self.ax.set_ylabel('Power (dBm)')
            x_ticks = np.arange(dataframe['MHz'].min(), dataframe['MHz'].max() + 30, 30)
            self.ax.set_xticks(x_ticks)
            self.canvas.draw()
        except Exception as e:
            logging.error(f"Error updating chart: {e}")

    def display_map(self, map_html):
        # Display the Folium map in the Tkinter application
        map_label = HTMLLabel(self.map_frame, html=map_html)
        map_label.pack(fill="both", expand=True)

    def create_map_results(self):
        pass
