from flask import Flask, request, jsonify
from datetime import datetime
from korean_lunar_calendar import KoreanLunarCalendar

app = Flask(__name__)

gan = ["갑","을","병","정","무","기","경","신","임","계"]
ji = ["자","축","인","묘","진","사","오","미","신","유","술","해"]

def ganji_year(year):
    base = 1984
    diff = year - base
    return gan[diff % 10] + ji[diff % 12]

def ganji_month(year, month_index):
    base = (year * 12 + month_index)
    return gan[base % 10] + ji[month_index % 12]

def ganji_day(dt):
    base = datetime(1984, 2, 2)
    diff = (dt - base).days
    return gan[diff % 10] + ji[diff % 12]

def ganji_hour(day_gan, hour):
    index = (gan.index(day_gan) * 2 + hour // 2) % 10
    return gan[index] + ji[(hour // 2) % 12]

def get_month_index(dt):
    month = dt.month
    
    if month == 1:
        return 11
    elif month == 2:
        return 0
    elif month == 3:
        return 1
    elif month == 4:
        return 2
    elif month == 5:
        return 3
    elif month == 6:
        return 4
    elif month == 7:
        return 5
    elif month == 8:
        return 6
    elif month == 9:
        return 7
    elif month == 10:
        return 8
    elif month == 11:
        return 9
    else:
        return 10

@app.route('/saju', methods=['GET'])
def saju():
    birth = request.args.get('birth')
    calendar_type = request.args.get('calendar', 'solar')

    try:
        dt = datetime.strptime(birth, "%Y-%m-%d %H:%M")
    except:
        return jsonify({"error": "형식 오류: YYYY-MM-DD HH:MM"})

    cal = KoreanLunarCalendar()

    if calendar_type == "lunar":
        try:
            cal.setLunarDate(dt.year, dt.month, dt.day, False)
        except:
            return jsonify({"error": "음력 변환 오류"})
        
        dt = datetime(cal.solarYear, cal.solarMonth, cal.solarDay, dt.hour, dt.minute)
    else:
        cal.setSolarDate(dt.year, dt.month, dt.day)

    month_index = get_month_index(dt)

    year_g = ganji_year(dt.year)
    month_g = ganji_month(dt.year, month_index)
    day_g = ganji_day(dt)
    hour_g = ganji_hour(day_g[0], dt.hour)

    return jsonify({
        "input": {
            "calendar": calendar_type,
            "birth": birth
        },
        "converted_solar": {
            "year": dt.year,
            "month": dt.month,
            "day": dt.day
        },
        "saju": {
            "year": year_g,
            "month": month_g,
            "day": day_g,
            "hour": hour_g
        }
    })
