#the original file of movies_metadata was uploaded (34445126 bytes)
from google.colab import files


uploaded = files.upload()


#load and clean the data
import os
import pandas as pd
import numpy as np


important_columns = [
   'id',
   'title',
   'original_title',
   'genres',
   'budget',
   'revenue',
   'release_date',
   'runtime',
   'vote_average',
   'vote_count',
   'popularity',
   'production_companies',
   'production_countries',
   'spoken_languages',
   'original_language'
]


df_clean = df[important_columns].copy()
df_clean = df_clean.drop_duplicates()
df_clean = df_clean.dropna(subset=['title'])


numeric_columns = [
   'budget',
   'revenue',
   'runtime',
   'vote_average',
   'vote_count',
   'popularity'
]


for col in numeric_columns:
   df_clean[col] = pd.to_numeric(
       df_clean[col], errors='coerce'
   )


df_clean['budget'] = df_clean['budget'].replace(0, np.nan)
df_clean['revenue'] = df_clean['revenue'].replace(0, np.nan)


output_path = '/content/movies_metadata_cleaned.csv'


df_clean.to_csv(output_path, index=False)
original_size = os.path.getsize('/content/movies_metadata.csv') / (1024**2)


cleaned_size = os.path.getsize(
   output_path
) / (1024**2)


print("\nCLEANING RESULTS")
print("Original rows and columns:", df.shape)
print("Cleaned rows and columns:", df_clean.shape)
print(f"Original size: {original_size:.2f} MB")
print(f"Cleaned size: {cleaned_size:.2f} MB")

#the cleaned data was downloaded and uploaded to GitHub
from google.colab import files


files.download('/content/movies_metadata_cleaned.csv')
