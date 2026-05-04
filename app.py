from flask import Flask, request, jsonify
from datetime import datetime, timedelta
from skyfield.api import load
import numpy as np
from korean_lunar_calendar import KoreanLunarCalendar

app = Flask(__name__)

ts = load.timescale()
eph = load('de421.bsp')

earth = eph['earth']
sun = eph['sun']

# 24절기 황경
SOLAR_TERMS = [
    315, 330, 345, 0, 15, 30, 45, 60, 75, 90, 105, 120,
    135, 150, 165, 180, 195, 210, 225, 240, 255, 270, 285, 300
]

gan = ["甲","乙","丙","丁","戊","己","庚","辛","壬","癸"]
ji = ["子","丑","寅","卯","辰","巳","午","未","申","酉","戌","亥"]

def solar_longitude(t):
    astrometric = earth.at(t).observe(sun)
    apparent = astrometric.apparent()
    lon, lat, distance = apparent.ecliptic_latlon()
    return lon.degrees % 360

def find_solar_terms(year):
    results = []
    start = datetime(year, 1, 1)
    
    for deg in SOLAR_TERMS:
        dt = start
        for _ in range(366):
            t = ts.utc(dt.year, dt.month, dt.day)
            lon = solar_longitude(t)
            
            if abs(lon - deg) < 1:
                results.append((deg, dt))
                break
            dt += timedelta(hours=6)
    
    return sorted(results, key=lambda x: x[1])

def get_month_index(dt, solar_terms):
    for i, (deg, term_date) in enumerate(solar_terms):
        if dt < term_date:
            return (i - 1) % 12
    return 11

def ganji_year(year):
    base = 1984
    diff = year - base
    return gan[diff % 10] + ji[diff % 12]

def ganji_day(date):
    base_date = datetime(1984, 2, 2)
    diff = (date - base_date).days
    return gan[diff % 10] + ji[diff % 12]

def ganji_hour(day_gan, hour):
    hour_branch = (hour // 2) % 12
    day_index = gan.index(day_gan)
    stem_index = (day_index * 2 + hour_branch) % 10
    return gan[stem_index] + ji[hour_branch]

def ganji_month(year, month_index):
    base = (year * 12 + month_index)
    return gan[base % 10] + ji[month_index % 12]

@app.route('/saju', methods=['GET'])
def saju():
    birth = request.args.get('birth')  # YYYY-MM-DD HH:MM
    
    try:
        dt = datetime.strptime(birth, "%Y-%m-%d %H:%M")
    except:
        return jsonify({"error": "형식 오류"})

    # 절기 계산
    solar_terms = find_solar_terms(dt.year)

    # 월 index 계산
    month_index = get_month_index(dt, solar_terms)

    # 음력 변환
    cal = KoreanLunarCalendar()
    cal.setSolarDate(dt.year, dt.month, dt.day)

    # 사주 계산
    year_g = ganji_year(dt.year)
    month_g = ganji_month(dt.year, month_index)
    day_g = ganji_day(dt)
    hour_g = ganji_hour(day_g[0], dt.hour)

    return jsonify({
        "saju": {
            "year": year_g,
            "month": month_g,
            "day": day_g,
            "hour": hour_g
        },
        "lunar": {
            "year": cal.lunarYear,
            "month": cal.lunarMonth,
            "day": cal.lunarDay,
            "leap": cal.isIntercalation
        },
        "solar_terms": solar_terms
    })

if __name__ == '__main__':
    app.run()
