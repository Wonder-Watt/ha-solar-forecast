<img src="custom_components/wonder_watt_solar/brand/icon.png" alt="" width="96" align="right">

# Wonder Watt Solar Forecast for Home Assistant

Today's solar for your panels and the next two days, half hour by half hour, in Home Assistant: as sensors, and as the
forecast line in the Energy dashboard. Free with a [Wonder Watt Solar Forecast](https://www.wonderwatt.com/solar-forecast/).

![A Home Assistant dashboard showing today's and tomorrow's solar forecast as half-hourly bars](images/dashboard.png)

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

<img src="images/setup.png" alt="Adding the integration: paste your feed address" width="49%"> <img src="images/energy-dashboard.png" alt="The forecast in the Energy dashboard" width="49%">

The forecast is fetched once a day, just after 6am where your panels are, ready for the day ahead.

## Sensors

| Sensor | What it shows |
|---|---|
| Today, Tomorrow, Day 3 | The day's forecast in kWh. Each has every half hour as a `detailedForecast` attribute, in the same shape as Solcast's, plus the rating, best hours and peak. |
| Power now, Power next half hour | Forecast solar power (kW) for this half hour and the next. |
| Energy this hour, Energy next hour | Forecast solar energy (kWh) for this clock hour and the next. |
| Remaining today | What's still to come today (kWh). |
| Best hours today | For example "10:00 to 15:00". |

![The Wonder Watt Solar Forecast device and its sensors](images/device.png)

Made a new feed address on your Solar Forecast page? Open the integration and choose **Reconfigure** to paste it: the
sensors keep their names and history.

Forecast by Wonder Watt from Open-Meteo.com weather data (CC BY 4.0).

## Show it as bars

<img src="images/dashboard-phone.png" alt="The same dashboard on a phone" width="260" align="right">

The dashboard above uses the [ApexCharts card](https://github.com/RomRider/apexcharts-card). Install it from HACS
(search for **apexcharts-card**), then edit a dashboard, add a **Manual** card and paste:

```yaml
type: custom:apexcharts-card
header:
  show: true
  title: Today, half hour by half hour
graph_span: 17h
span:
  start: day
  offset: +4h
now:
  show: true
  label: Now
yaxis:
  - min: 0
    decimals: 1
    apex_config:
      title:
        text: kW
      forceNiceScale: true
      tickAmount: 4
apex_config:
  chart:
    height: 240
  legend:
    show: false
  plotOptions:
    bar:
      columnWidth: 80%
      borderRadius: 2
  grid:
    padding:
      right: 24
series:
  - entity: sensor.wonder_watt_solar_forecast_today
    name: Forecast
    type: column
    color: "#f59300"
    unit: kW
    data_generator: |
      return entity.attributes.detailedForecast.map(p => [new Date(p.period_start).getTime(), p.pv_estimate]);
```

For tomorrow, use `sensor.wonder_watt_solar_forecast_tomorrow`, change the offset to `+28h` and leave out `now`. The
chart shows 4am to 9pm; change `offset` and `graph_span` for longer summer days.

Want to say where it comes from? Add a Markdown card underneath:

```yaml
type: markdown
text_only: true
content: >-
  <small>Forecast by [Wonder Watt](https://www.wonderwatt.com/solar-forecast/) ·
  weather data by [Open-Meteo.com](https://open-meteo.com/) (CC BY 4.0)</small>
```

## Privacy

Your feed address is private: anyone with it can read your forecast. The integration only ever calls that address, once a
day. Need a new one? Choose **New address** on your Solar Forecast page, then **Reconfigure** here.

## Licence

MIT. See [LICENSE](LICENSE).
