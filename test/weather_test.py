from interview import weather
import io
from hypothesis import given, strategies as st
import csv
import re

@st.composite
def raw_weather_data(draw):
    # Generate the raw data per station
    csv_data_generated = list()
    stations = draw(st.lists(st.text(st.characters(exclude_characters=[",", "\n", "\r"])))) # Escapes not supported
    for station in stations:
        data_points = draw(st.integers())

        for _ in range(data_points):
            # NOTE:
            # Both test and tested code make use of Python's float parsing.
            # Validate the temperature data will conform exactly to current Python's specified float grammar:
            # https://docs.python.org/3/reference/lexical_analysis.html#floating-point-literals
            # String conversion from randomly generated float, as done in these tests,
            # might not explore the full language defined by that grammar.

            # NOTE:
            # Validate the date data will always conform to the date specifier below.
            csv_data_generated.append((station,
                                       datetime.strftime(draw(st.datetime()), "%m/%d/%Y %H:%M:%S %p"),
                                       str(draw(st.floats()))))


    # Reverse-time-order the data; return as csv-formatted string.
    return "\n".join(",".join(i) for i in reversed(sorted(lambda tup: tup[1], csv_data_generated)))



@given(raw_weather_data())
def runs_without_error(data):
    weather.process_csv(io.StringIO(data), io.StringIO())

@given(raw_weather_data())
def output_valid_csv_with_correct_number_of_columns():
    reader = io.StringIO(data)
    writer = io.StringIO()
    weather.process_csv(reader, writer)
    for i, line in enumerate(writer):
        assert line.count(",") == 5, f"Line {i} of output does not contain exactly 6 columns."

@given(raw_weather_data())
def output_includes_specified_header():
    reader = io.StringIO(data)
    writer = io.StringIO()
    weather.process_csv(reader, writer)
    # TODO newline
    # NOTE: validate that this is actually the specified header.
    assert writer.readline()[:-1] == "Station Name,Date,Min Temp,Max Temp,First Temp,Last Temp", \
        "Output has incorrect header."

@given(raw_weather_data())
def sets_of_dates_align():
    # Likely to catch mismatched date formats.
    # Likely to catch bugs that add or drop timestamps.
    reader = io.StringIO(data)
    writer = io.StringIO()
    weather.process_csv(reader, writer)
    # Compare set of date strings in reader with set of date strings in writer
    reader_date_strings = set(re.findall("[0-9][0-9]/[0-9][0-9]/[0-9][0-9][0-9][0-9]", reader))
    writer_date_strings = set(re.findall("[0-9][0-9]/[0-9][0-9]/[0-9][0-9][0-9][0-9]", writer))
    assert reader_date_strings == writer_date_strings, "Input and output dates do not match."

@given(raw_weather_data())
def float_precision_preserved():
    reader = io.StringIO(data)
    writer = io.StringIO()
    weather.process_csv(reader, writer)
    # Pair up reader floats with writer floats, and ensure everything matches
    # except that integers are precision-extended.


# TODO test with different locales; other relevant envvars
