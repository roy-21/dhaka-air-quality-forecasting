# Dhaka Air Quality Forecasting

Dhaka's air is bad, especially in winter. I wanted to see how bad it really is, and whether tomorrow's PM2.5 can be predicted from today's data.

I used 12 years of hourly data from the Darussalam station, tried a few models and made a small website to show the results.

**Website:** https://dhaka-air-quality-forecasting.vercel.app

It shows past data only, it is not a live forecast.

## What I found

- Winter is about 5 times worse than the monsoon (around 180 vs 35 µg/m³).
- 99% of days are above the WHO limit of 15 µg/m³. Half are above the Bangladesh limit of 65.
- The air is cleanest around 4 pm and gets worse at night.
- Winter days with little wind are more polluted (204 vs 161 µg/m³ on windy days).
- I expected a clear drop in the 2020 lockdown, but didn't find one. It was lower than 2018 and 2019, but about the same as 2015-2017.

![Daily PM2.5 by month](reports/figures/pm25_by_month.png)

## Predicting the next day

The models use PM2.5 from the last few days, today's weather and the time of year. I trained them on July 2015 to 2022, used 2023 for validation and kept 2024 for the final test. The baseline just says tomorrow will be the same as today.

| Model | MAE 2023 | MAE 2024 | RMSE 2024 | Bad days caught | Correct warnings |
|---|---|---|---|---|---|
| Baseline | 23.7 | 20.6 | 31.0 | 88% | 91% |
| Linear regression | 20.4 | 18.3 | 26.7 | 85% | 95% |
| LightGBM | 22.5 | 17.4 | 26.2 | 87% | 89% |
| LSTM (average of 5 runs) | 21.1 | 17.6 | 25.8 | 87% | 94% |

Errors are in µg/m³. A bad day means above 65. The last two columns are for 2024.

All three models beat the baseline on average error, but none of them is a clear winner. They also don't catch more bad days than the baseline, and they miss sudden peaks. The website uses linear regression because it did best on 2023 and it is easy to explain.

![Real and predicted PM2.5 in 2024](reports/figures/model_test_2024.png)

## Problems with the data

- It is only one station, so it doesn't speak for the whole city.
- A lot of days are missing. The 2024 test has only 214 days.
- The weather is from a model (ERA5), not measured at the station, and it has no rain.

## Files

- `notebooks/01_data_cleaning.ipynb` - fixes the dates, removes bad values, makes daily averages
- `notebooks/02_analysis.ipynb` - charts and patterns
- `notebooks/03_models.ipynb` - baseline, linear regression, LightGBM
- `notebooks/04_lstm.ipynb` - LSTM
- `src/make_app_data.py` - makes the small data files for the website
- `app/` - the website (Flask)

## Running it

Website only:

```
pip install flask
python app/app.py
```

Then open http://127.0.0.1:5000.

For the notebooks, install everything with `pip install -r requirements.txt` and download the two datasets below. Put the four CAMS-BD Excel files in `data/raw/CAMS-BD/`, and unzip the weather data into `data/raw/`. Run the notebooks in order.

In notebooks 3 and 4, set `folder` to where your csv files are. I ran those two on Google Colab. The LSTM also needs Keras, which Colab already has.

## Data

- PM2.5: [CAMS-BD](https://data.mendeley.com/datasets/hwmzyh5w4w/1) by Nafis Wadud Ansari and Abid Hasan Rafi. Measured by the Department of Environment, Bangladesh.
- Weather: [Dhaka Division CAMS-ERA5 dataset](https://data.mendeley.com/datasets/htz4fhttr4/1) by Md Abdur Rahman, Shabbo Das, Rokshana Akter Riya and Md. Fatin Nibbrash Nakib. I only used the weather from it, not the PM2.5.

Both are CC BY 4.0. My code is under Apache 2.0.

## Contact

Sojib Chandra Roy  
Email: rcsojib.cse1@gmail.com  
Phone: +880 1312-026018

I'm open to research and job positions.
