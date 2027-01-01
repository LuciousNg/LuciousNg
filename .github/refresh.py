"""Refresh all panels together using one weather observation and one calendar."""
from datetime import date, timedelta
from pathlib import Path
import sys
import json
import xml.etree.ElementTree as ET

from atmosphere import Hanoi
import weather
import scenery
import garden

ROOT=Path(__file__).resolve().parents[1]
CACHE=ROOT/".github/activity.json"


def panels(state, days):
    sky=Hanoi(state)
    return {"willow.svg":weather.render(sky),
            "garden.svg":garden.render(days,sky),
            "workspace.svg":scenery.inventory(sky)}


def refresh():
    state=weather.fetch_weather()
    print(state)
    cache=None
    if "--calendar" in sys.argv or not CACHE.exists():
        try:
            days=garden.fetch_calendar()
            cache=json.dumps({"start":min(days).isoformat(),
                              "levels":"".join(str(days[d]) for d in sorted(days))})
        except (OSError, ValueError) as exc:
            if not CACHE.exists():
                raise
            print(f"::warning::Using previous contribution calendar: {exc}")
    if cache is None:
        data=json.loads(CACHE.read_text(encoding="utf8"))
        start=date.fromisoformat(data["start"])
        days={start+timedelta(days=i):int(c) for i,c in enumerate(data["levels"])}
    rendered=panels(state,days)
    for svg in rendered.values():
        ET.fromstring(svg)
    for name,svg in rendered.items():
        (ROOT/"assets"/name).write_text(svg,encoding="utf8",newline="\n")
    if cache:
        CACHE.write_text(cache+"\n",encoding="utf8",newline="\n")


if __name__=="__main__":
    refresh()
