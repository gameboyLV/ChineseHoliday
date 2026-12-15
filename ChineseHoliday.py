import urllib.request
from datetime import date, datetime, time, timedelta


class ChineseHoliday:
    specific_holiday_url = "https://gameboylv.github.io/ChineseHoliday/data/%s.txt"
    specific_workday_url = "https://gameboylv.github.io/ChineseHoliday/data/%s_w.txt"
    work_start_time = time(9, 0)
    work_end_time = time(17, 30)

    _holiday = {}

    @staticmethod
    def _download(url):
        with urllib.request.urlopen(url) as response:
            return response.read().decode("utf-8")

    @staticmethod
    def _parse_dates(year, text):
        days = []
        for line in text.splitlines():
            line = line.strip()
            if len(line) != 4:
                continue
            days.append(date(year, int(line[0:2]), int(line[2:4])))
        return days

    @classmethod
    def _holiday_of_year(cls, year):
        holiday = []
        day = date(year, 1, 1)
        end = date(year + 1, 1, 1)
        while day < end:
            if day.weekday() >= 5:
                holiday.append(day)
            day += timedelta(days=1)

        try:
            for item in cls._parse_dates(year, cls._download(cls.specific_holiday_url % year)):
                if item not in holiday:
                    holiday.append(item)
            for item in cls._parse_dates(year, cls._download(cls.specific_workday_url % year)):
                if item in holiday:
                    holiday.remove(item)
        except Exception:
            pass

        holiday.sort()
        return holiday

    @classmethod
    def get_holiday(cls, year, month=None):
        if year not in cls._holiday:
            cls._holiday[year] = cls._holiday_of_year(year)
        holiday = cls._holiday[year]
        if month is None:
            return holiday
        return [item for item in holiday if item.month == month]

    @classmethod
    def is_working_day(cls, day):
        if isinstance(day, datetime):
            day = day.date()
        return day not in cls.get_holiday(day.year)

    @classmethod
    def is_working_time(cls, moment):
        current = moment.time()
        return cls.is_working_day(moment) and cls.work_start_time <= current < cls.work_end_time
