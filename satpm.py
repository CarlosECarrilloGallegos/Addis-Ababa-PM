### This code takes the PM25 monthly readings from SATPM data https://sites.wustl.edu/acag/surface-pm2-5/#V6.GL.02.04 at
## the site of an Addis Ababa Reference monitor: https://explore.openaq.org/locations/6136582


#Import relevant packages
import xarray as xr #for handling netcdf files
import pandas as pd #for data manipulation in python
import numpy as np # for array manipulation
import glob #to sort files


#select the years for which data is wanted 
time = ['2016','2017','2018','2019','2020','2021','2022','2023']

#create an empty list to append all of the data
pm_all = []

#We want to loop throgh every year and every file for each year (12 files for each year)
for i in time:
    #for a year, grab the specific files you are looking for
    # glob just grabs the name of those files
    # the * says to grab any name that ends in .nc , assuming no other files in the folder have .nc, it will pick all relevent files
    #in this setup, each year has its own folder
    # for example, in 2016, we look in the folder '2016/*n.c' for any file ending in .nc
    filelist = sorted(glob.glob(i + '/*.nc'))

    # now we loop through each file to extract the grid cell we are searching for
    #enumerate just grabs the index value (0-11 for the 12 files;Python is indexed at 0 as opposed to R, which is indexed at 1), and the actual file name
    for index,j in enumerate(filelist):
        print(index) #to see how fast it is progressing
        data = xr.open_dataset(filelist[index],engine='netcdf4') #We open the .nc file using xarray and the netcdf engine
        pm_df = data.to_dataframe() #We convert to a pandas object which is easier to work with
        pm_df = pm_df.reset_index() #resetting the index gets the columns in a format we can better interpret
        #Here, we pull the specific grid cell associated with the reference monitor.
        #The lat and lon are sourced from the link above
        aa_location = pm_df[(pm_df['lat']==9.015) & (pm_df['lon']== 38.744999)]
        #we add the value for this month and year to the list we created before.
        pm_all.append(aa_location)


#Now, we've looped through all 8 years, all 12 months
#We convert our list to a pandas data frame that we can easily export to a csv.
frame = pd.concat(pm_all)
frame = pd.DataFrame(frame)

## One more step before outputting, we want to add the month and year to each row of data
#first, we make a list of years (12 values for each year to go with each month in the year)
year_list = [[2016]*12,[2017]*12,[2018]*12,[2019]*12,[2020]*12,[2021]*12,[2022]*12,[2023]*12]

#This line just makes the list into a pandas column we can work with
#We convert the list to an array using np.array 
#As an array, we can transpose the years to invert the order
#We make a DataFrame out of this object and use melt() to get the year values in order (i.e 2016 12 times, then 2017 12 times, etc..)
#we rename the value column to year, and then extract only the year column.
#this is then assigned to 'years'
years = pd.DataFrame(np.array(year_list).T).melt().rename(columns={'value':'year'})['year']

#creating months is much easier
#a list of 1-12 repeated 8 times
months = [1,2,3,4,5,6,7,8,9,10,11,12]*8

#add the month, year values to the final data frame
frame['year'] = years
frame['month'] = months

#re-order so year, month are first
frame =  frame[['year','month','lat','lon','PM25']]

#write to csv, exclude index column as it is not useful
frame = frame.to_csv('aa_time_series.csv',index=False)