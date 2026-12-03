"""Constants for the Wonder Watt Solar Forecast."""

DOMAIN = "wonder_watt_solar"
NAME = "Wonder Watt Solar Forecast"
CONF_FEED_URL = "feed_url"

# A bare feed code (what follows /feed/ in the address) is read from here.
FEED_BASE = "https://app.wonderwatt.com/api/public/sun/feed/"

# The day's forecast is fetched at this hour where the panels are (the hour the morning email goes out).
REFRESH_HOUR = 6
