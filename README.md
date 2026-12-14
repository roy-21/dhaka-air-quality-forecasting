# Dhaka Air Quality Forecasting

Analysis of air pollution in Dhaka, Bangladesh, and next-day PM2.5 forecasting from 12 years of ground-station measurements. It includes four notebooks and a small Flask web app.

**Web app:** https://dhaka-air-quality-forecasting.vercel.app (past data, not a live forecast)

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

## Findings

All numbers are for the Darussalam station, November 2012 to December 2024. The wind result starts in July 2015, when the weather data starts.

- Winter PM2.5 averages about 180 µg/m³, 5 times the monsoon level (about 35 µg/m³).
- 99% of days are above the WHO 24-hour guideline (15 µg/m³), and half are above the Bangladesh standard (65 µg/m³).
- PM2.5 is lowest around 4 pm and high at night.
- There is no sign of improvement: 2022, 2023 and 2024 are the highest of the 9 years with enough data.
- The 2020 lockdown period was lower than 2018 and 2019, but about the same as 2015-2017, so its effect is not clear.
- Low wind goes with higher pollution: winter days with low wind average about 204 µg/m³, and days with high wind about 161 µg/m³.

![Daily PM2.5 by month](reports/figures/pm25_by_month.png)

## Model results

Task: at the end of a day, predict the next day's average PM2.5 at Darussalam. Trained on data from July 2015 to 2022, with 2023 for validation and 2024 for the final test (214 days with complete data). The baseline says tomorrow will be the same as today.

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

## How it works

1. **Cleaning** (`01_data_cleaning.ipynb`): fix the dates, remove bad values and make daily averages. A day needs at least 18 hours of PM2.5.
2. **Analysis** (`02_analysis.ipynb`): month, season, year, hour, limits, the 2020 lockdown and weather. One station is used, so that a change of station does not look like a trend.
3. **Models** (`03_models.ipynb`): baseline, linear regression and LightGBM, with SHAP to see what LightGBM uses. The inputs are PM2.5 of the last days, today's weather and the time of year. Data is split by time, never shuffled.
4. **LSTM** (`04_lstm.ipynb`): a neural network on the last 7 days, for comparison.
5. **Web app** (`app/`): made with Flask. It uses linear regression, which was the best on validation and is the easiest to explain.

## Limits

- The results are for one station, not for all of Dhaka.
- Many days are missing. The 2024 test has only 214 days.
- The weather is modelled, has no rain data and is published a few days late, so a live forecast would need another weather source.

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
python app/app.py
```

Then open http://127.0.0.1:5000. The data files of the app are already in `app/data/`. To make them again after notebook 1, run `python src/make_app_data.py`.

To deploy it on Vercel, import this repository and set the Root Directory to `app`.

## License

The code is under the Apache 2.0 license (see `LICENSE`). The two datasets have their own license (CC BY 4.0).

## Author

**Sojib Chandra Roy**

Open to research and job positions.

- Email: [rcsojib.cse1@gmail.com](mailto:rcsojib.cse1@gmail.com)
- Phone: +880 1312-026018
- GitHub: [roy-21](https://github.com/roy-21)
