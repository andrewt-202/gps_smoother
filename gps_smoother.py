import numpy as np
import pandas as pd
from scipy.signal import savgol_filter
import gpxpy
import gpxpy.gpx

def read_gpx_file(file_path):
    with open(file_path, 'r') as gpx_file:
        gpx = gpxpy.parse(gpx_file)

    data = []
    for track in gpx.tracks:
        for segment in track.segments:
            for point in segment.points:
                data.append([point.latitude, point.longitude, point.time])
    return data

def smooth_gps_data(data, window_length=19, polyorder=2):
    # Convert data to DataFrame for convenience
    df = pd.DataFrame(data, columns=['latitude', 'longitude', 'time'])

    # Remove points with (0.0, 0.0)
    df = df[(df['latitude'] != 0.0) | (df['longitude'] != 0.0)].reset_index(drop=True)

    # Apply Savitzky-Golay filter for smoothing
    if len(df) >= window_length:
        df['latitude'] = savgol_filter(df['latitude'], window_length, polyorder)
        df['longitude'] = savgol_filter(df['longitude'], window_length, polyorder)

    return df[['latitude', 'longitude', 'time']].values.tolist()

def save_to_gpx(data, output_file):
    gpx = gpxpy.gpx.GPX()
    gpx_track = gpxpy.gpx.GPXTrack()
    gpx.tracks.append(gpx_track)
    gpx_segment = gpxpy.gpx.GPXTrackSegment()
    gpx_track.segments.append(gpx_segment)

    for lat, lon, time in data:
        gpx_segment.points.append(gpxpy.gpx.GPXTrackPoint(lat, lon, time=time))

    with open(output_file, 'w') as f:
        f.write(gpx.to_xml())

# Example usage
if __name__ == '__main__':
    # Replace 'your_file.gpx' with the actual path to your GPX file
    input_file = 'gps.gpx'
    output_file = 'smoothed_outputgpt.gpx'

    gpx_data = read_gpx_file(input_file)
    smoothed_data = smooth_gps_data(gpx_data)
    save_to_gpx(smoothed_data, output_file)
    print(f"Smoothed GPX data saved to {output_file}")
