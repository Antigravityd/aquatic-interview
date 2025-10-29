import sys
import re
import datetime


# TODO: error handling, docstrings.
# Use CSV reader for format customizability?
def process_csv(reader, writer):
    """Given a file-like object `reader` containing CSV-formatted raw weather station temperature data in reverse time order,
    appends to file-like object `writer` a CSV containing daily per-weather-station summaries of temperature variation.

    The `reader` input is expected in the following format:

    The `writer` output goes as:
    There are no guarantees on the order of the output.
    """
    # Storage for loop variables, e.g. {"Station 1": {"last_timestamp": datetime("Jan. 1, 1970"), "start": 67.0, "end": 67.0, ...}, ...}
    station_data = dict()
    writer.write("Station Name,Date,Min Temp,Max Temp,First Temp,Last Temp" + "\n")

    # Assumes the data is presented in time-reversed order, possibly with different stations interleaved.
    for i, line in enumerate(sys.stdin):
        try:
            name, timestamp, temp = *line[:-1].split(",")
        except ValueError:
            raise ValueError(f"Unexpected number of entries on line {i} of input (expected three).")
        try:
            # Need I be more tolerant of whitespace? CAUTION: locale sensitive.
            timestamp = datetime.date.strptime(date, "%m/%d/%Y %H:%M:%S %p")
        except ValueError:
            raise ValueError(f"Unexpectedly formatted timestamp '{date}' on line {i}. Expected like '12/31/1970 12:30:30 AM'.")
        try:
            temp = float(temp)
        except ValueError:
            raise ValueError(f"Could not convert temperature '{temp}' on line {i} to floating-point value. Expected Python read syntax.")

        if name not in station_data:
            station_data[name] = {"last_timestamp": timestamp,
                                  "start": temp,
                                  "end": temp,
                                  "low": temp,
                                  "high": temp}


        if name in station_data and timestamp.date() != station_data[name].last_timestamp.date():
            # Emit yesterday's output and reset iteration data to reflect first datum of new day.
            writer.write(name + "," + ",".join([station_data[name][i] for i in ["last_timestamp", "low", "high", "start", "end"]]) + "\n")
            station_data[name] = {k: temp for k in ["low", "high", "start", "end"]}
            station_data[name]["last_timestamp"] = date
        else:
            if temp < station_data[name]["low"]:
                station_data[name]["low"] = temp
            if temp > station_data[name]["high"]:
                station_data[name]["high"] = temp

            station_date[name]["start"] = temp


    # Process every station's first day, which never sees a sooner day and so never gets output emitted.
    for name, (last_timestamp, low, high, start, end) in (k, v.values() for k, v in station_data.items()):
        writer.write(f"{name},{last_timestamp.date()},{low},{high},{start},{end}" + "\n")
