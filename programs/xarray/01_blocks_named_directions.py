"""Understanding 103 Packages, chapter 7: simplydata and xarray
Program 1 of 1: Blocks with named directions

What xarray is for: xarray works with blocks of numbers whose directions have names, such as time, depth and
place. You can choose by a name or a date instead of a position, and read and save netCDF files.

What this program does: It works with directions by name and label: it gives labels, chooses by label, finds
the nearest place, averages along a direction, takes away the usual value of each month, and shows what a
netCDF file holds.

Read it from the first line to the last. Each step says in plain words what it does and which xarray job it
is. You do not need to know xarray to read it. Run it with: python
programs/xarray/01_blocks_named_directions.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table island: the height of a made-up island at each place of a grid, in metres;
# below 0 is the sea.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("island")
table.show_first_rows(3)

# ---- Step 2: Find the names of the directions
# This makes a block of the heights, placed by east and north. find_direction_names() gives the names of its
# directions.
# xarray job: reading the dimension names (dims).
block = sdata.number_block(table, directions_named=["east", "north"], values="height")
block.find_direction_names()

# ---- Step 3: Give a direction labels
# Each position of a direction can have a label, such as a date or a distance. Here east gets the distance in
# metres: 0, 1000, 2000 and so on.
# xarray job: assigning coordinates (assign_coords).
block.add_labels_to("east", sdata.number_list(0, to=14000, step=1000))

# ---- Step 4: Get the labels of a direction
# get_labels_of() gives the labels of one direction back.
# xarray job: reading coordinates.
block.get_labels_of("east").show()

# ---- Step 5: Keep a part by its labels
# keep_where() chooses by label instead of position: here the part from 2000 to 5000 metres east.
# xarray job: choosing by coordinate values (sel).
part = block.make_copy()
part.keep_where("east", is_between=[2000, 5000])
part.find_shape()

# ---- Step 6: Remove a part by its labels
# remove_where() removes the north labels 0 and 1.
# xarray job: dropping by coordinate values (drop_sel).
part.remove_where("north", is_one_of=[0, 1])
part.find_shape()

# ---- Step 7: Get the number nearest to a place
# get_numbers_nearest_to() finds the labels nearest to the ones you give, as for the grid cell nearest a
# station: here 7300 metres east and north 6.8.
# pandas job: choosing the nearest coordinate (sel with method nearest).
height = block.get_numbers_nearest_to(east=7300, north=6.8)
print(height)

# ---- Step 8: Find the average along a direction
# find_average(over="north") averages over north, so one number is left for each east.
# NumPy job: taking the mean over a named dimension.
block.find_average(over="north").show()

# ---- Step 9: Take away the usual value of each month
# This reads the visitors of two made-up museums each month and makes a block by museum and month.
# turn_into_change_from_average(in_each="month") takes the average of all Januaries from each January, and so
# on, so the numbers say how far each month was from usual.
# xarray job: computing anomalies (groupby month minus the monthly mean).
visitors = sdata.get_example("visitors")
monthly = sdata.number_block(visitors, directions_named=["museum", "month"], values="visitors")
monthly.turn_into_change_from_average(in_each="month")
print(monthly.get_number_at(museum=0, month=0))

# ---- Step 10: See what a file holds
# This saves the island block as a netCDF file. sdata.show_whats_inside() shows what the file holds without
# reading its numbers: its directions, sizes and labels.
# xarray job: reading the header of a netCDF file (open_dataset).
block.save("island.nc")
sdata.show_whats_inside("island.nc")


# ---- What you learned
# You can find the names of the directions, give a direction labels and get them back, keep and remove parts
# by label, get the number nearest a place, average along a direction, take away the usual value of each
# month, and see what a netCDF file holds.
