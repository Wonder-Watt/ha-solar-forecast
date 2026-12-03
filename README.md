<img src="custom_components/wonder_watt_solar/brand/icon.png" alt="" width="96" align="right">

# Wonder Watt Solar Forecast for Home Assistant

Today's solar for your panels and the next two days, half hour by half hour, in Home Assistant: as sensors, and as the
forecast line in the Energy dashboard. Free with a [Wonder Watt Solar Forecast](https://www.wonderwatt.com/solar-forecast/).

## Install

1. **HACS:** open HACS, choose the three dots menu > Custom repositories, add
   `https://github.com/Wonder-Watt/ha-solar-forecast` with type **Integration**, then find and download
   **Wonder Watt Solar Forecast**.
   **Manually:** copy `custom_components/wonder_watt_solar` into your Home Assistant `config/custom_components` folder.
2. Restart Home Assistant.
3. Get your feed address: sign up free at [wonderwatt.com/solar-forecast](https://www.wonderwatt.com/solar-forecast/),
   open the link in your email and choose **Get my feed**.
4. Settings > Devices & services > Add integration > **Wonder Watt Solar Forecast**, and paste your feed address.
5. For the Energy dashboard: Settings > Dashboards > Energy > Solar production, choose your solar sensor and tick
   **Wonder Watt Solar Forecast** under "Solar production forecast".

The forecast is fetched once a day, just after 6am where your panels are, ready for the day ahead.

## Sensors

| Sensor | What it shows |
|---|---|
| Today, Tomorrow, Day 3 | The day's forecast in kWh. Each has every half hour as a `detailedForecast` attribute, in the same shape as Solcast's, plus the rating, best hours and peak. |
| Power now, Power next half hour | Forecast solar power (kW) for this half hour and the next. |
| Energy this hour, Energy next hour | Forecast solar energy (kWh) for this clock hour and the next. |
| Remaining today | What's still to come today (kWh). |
| Best hours today | For example "10:00 to 15:00". |

Made a new feed address on your Solar Forecast page? Open the integration and choose **Reconfigure** to paste it: the
sensors keep their names and history.

Forecast by Wonder Watt from Open-Meteo.com weather data (CC BY 4.0).

## Privacy

Your feed address is private: anyone with it can read your forecast. The integration only ever calls that address, once a
day. Need a new one? Choose **New address** on your Solar Forecast page, then **Reconfigure** here.

## Licence

MIT. See [LICENSE](LICENSE).
