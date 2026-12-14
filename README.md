# Dhaka Air Quality Forecasting

Analysis of air pollution in Dhaka, Bangladesh, and next-day PM2.5 forecasting from ground-station measurements.

> **Status:** in progress. Results will be added as each stage is completed.

## Questions

1. How does PM2.5 in Dhaka change by year, season and hour of day?
2. How are weather conditions related to pollution levels?
3. How often does daily PM2.5 exceed the WHO guideline?
4. How did pollution levels during the 2020 lockdown compare with other years?
5. Can tomorrow's average PM2.5 be predicted better than by assuming it will equal today's?

## Data

[CAMS-BD: Hourly Air Quality and Meteorological Measurements Dataset](https://data.mendeley.com/datasets/hwmzyh5w4w/1)
by Nafis Wadud Ansari and Abid Hasan Rafi (DOI: 10.17632/hwmzyh5w4w.1, CC BY 4.0).

It contains hourly observations from Continuous Air Monitoring Stations run by the Department of Environment, Bangladesh, from November 2012 to January 2025. The raw files are not stored in this repository.

Weather comes from a second dataset: [District-Level CAMS Forecast-ERA5 dataset for Dhaka Division](https://data.mendeley.com/datasets/htz4fhttr4/1) by Md Abdur Rahman, Shabbo Das, Rokshana Akter Riya and Md. Fatin Nibbrash Nakib (CC BY 4.0). It provides hourly ERA5 temperature, humidity and wind for Dhaka district from July 2015. These are model estimates, not station measurements, and the PM values in that dataset are not used here.

## Findings so far

All numbers are for the Darussalam station, November 2012 to December 2024.

- Winter PM2.5 averages about 180 µg/m³, 5 times the monsoon level (about 35 µg/m³).
- 99% of days are above the WHO 24-hour guideline (15 µg/m³), and half are above the Bangladesh standard (65 µg/m³).
- PM2.5 is lowest around 4 pm and high at night.
- The 2020 lockdown period was lower than 2018 and 2019, but about the same as 2015-2017, so its effect is not clear.
- Low wind goes with higher pollution: winter days with low wind average about 204 µg/m³, and days with high wind about 161 µg/m³.

![Daily PM2.5 by month](reports/figures/pm25_by_month.png)

## Model results

Task: at the end of a day, predict the next day's average PM2.5 at Darussalam. Trained on data up to 2022, with 2023 for validation and 2024 for the final test (214 days with complete data). The baseline says tomorrow will be the same as today.

| Method | Validation MAE (2023) | Test MAE (2024) | Test RMSE (2024) | Bad days caught | Correct warnings |
|---|---|---|---|---|---|
| Baseline | 23.7 | 20.6 | 31.0 | 88% | 91% |
| Linear regression | 20.4 | 18.3 | 26.7 | 85% | 95% |
| LightGBM | 22.5 | 17.4 | 26.2 | 87% | 89% |
| LSTM (average of 5 runs) | 21.1 | 17.6 | 25.8 | 87% | 94% |

MAE and RMSE are in µg/m³. A bad day is above 65 µg/m³, and the last two columns are for the 2024 test.

- All three models have a lower average error than the baseline (LightGBM and LSTM by about 15%).
- No model is clearly the best. LightGBM and LSTM are almost equal on the test, and linear regression was the best on validation.
- The models do not catch more bad days than the baseline, and they miss sudden peaks.

![Real and predicted PM2.5 in 2024](reports/figures/model_test_2024.png)

## Planned approach

- **Cleaning:** merge the yearly Excel files, standardise station names and units, and report missing data.
- **Analysis:** compare the same stations across years, so that changes in station coverage are not mistaken for pollution trends.
- **Models:** persistence baseline, linear regression, LightGBM/XGBoost, and an LSTM for comparison.
- **Evaluation:** MAE and RMSE on a held-out later period. Data is split by time, never shuffled.
- **Explanation:** SHAP values for the main model.
- **Web app:** Flask, made to run on Vercel. It uses the linear regression, which was the best on validation.

## Project structure

```
data/raw/         original dataset files (not tracked)
data/processed/   cleaned data (not tracked)
notebooks/        cleaning, analysis and modelling notebooks
src/              script that makes the data files for the web app
app/              Flask web app
reports/figures/  saved charts
```

## Setup

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Then download both datasets from the links above:

- put the four CAMS-BD Excel files in `data/raw/CAMS-BD/`
- unzip the weather dataset so that the folder `dhaka_division_pm_aqi_proxy_dataset` is inside `data/raw/`

Run the notebooks in order, starting with `01_data_cleaning.ipynb`. Notebooks 3 and 4 read the files from the folder set in `folder`. The LSTM notebook also needs `keras` with a backend such as TensorFlow, which Google Colab already has.

To run the web app:

```
python src/make_app_data.py
python app/app.py
```

Then open http://127.0.0.1:5000.
