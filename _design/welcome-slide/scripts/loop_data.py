"""Write loop-data.js for templates/loop.html from the site's synced ChurchSuite events.

    loop_data.py <events.json> <out.js> [YYYY-MM-DD]

The date is the Sunday the loop will be shown (default: the next Sunday from today).
"This week" lists events in the six days after it, then the following Sunday,
so it is never empty.
"""
import datetime as dt
import json
import sys

# From the homepage's "How we gather": 1st Sunday The Gathering, 3rd EQUIP with communion, others EQUIP.
TABLES = 'Grab a drink and find a seat at any table'
DINNER = 'Stay for a simple sandwich dinner at the end'
TODAY = {
    'gathering': ['Today is all-age, so everyone stays together',
                  'We explore the big story of the Bible <span class="dim">in creative, interactive ways</span>',
                  'Stay for a shared sandwich dinner at the end'],
    'equip': [TABLES, '<b>Coopers Kids</b> for ages 3 to 13 <span class="dim">goes out after the singing</span>', DINNER],
    'communion': [TABLES, '<b>Coopers Kids</b> goes out after the singing <span class="dim">and comes back for communion</span>', DINNER],
}
NAMES = {'gathering': 'The Gathering', 'equip': 'EQUIP', 'communion': 'EQUIP with communion'}
MAX_ROWS = 4


def service(day):
    n = (day.day - 1) // 7 + 1
    return 'gathering' if n == 1 else 'communion' if n == 3 else 'equip'


def clock(hhmm):
    h, m = map(int, hhmm.split(':'))
    t = f'{(h - 1) % 12 + 1}' + (f':{m:02d}' if m else '')
    return t + ('pm' if h >= 12 else 'am')


def label(day):
    return f'{day:%a} {day.day} {day:%b}'


def main():
    events = json.load(open(sys.argv[1]))['events']
    if len(sys.argv) > 3:
        sunday = dt.date.fromisoformat(sys.argv[3])
    else:
        today = dt.date.today()
        sunday = today + dt.timedelta(days=(6 - today.weekday()) % 7)
    if sunday.weekday() != 6:
        sys.exit(f'{sunday} is not a Sunday')
    nxt = sunday + dt.timedelta(days=7)

    rows = []
    for e in sorted(events, key=lambda e: (e['date'], e['startTime'])):
        day = dt.date.fromisoformat(e['date'])
        if sunday < day < nxt:
            where = 'Online, on Zoom' if e['location'].strip().lower() == 'zoom' else e['location']
            rows.append({'day': label(day), 'time': clock(e['startTime']), 'title': e['title'], 'where': where})
    rows = rows[:MAX_ROWS - 1]

    # next Sunday: a special event from ChurchSuite replaces the usual service name
    special = [e for e in events if e['date'] == nxt.isoformat() and e['category'] == 'sunday']
    title = special[0]['title'] if special else NAMES[service(nxt)]
    rows.append({'day': label(nxt), 'time': clock(special[0]['startTime']) if special else '4pm',
                 'title': title, 'where': 'The Edge Community Centre'})

    data = {'sunday': sunday.isoformat(), 'today': {'service': NAMES[service(sunday)], 'lines': TODAY[service(sunday)]},
            'week': rows}
    with open(sys.argv[2], 'w') as f:
        f.write('window.LOOP = ' + json.dumps(data, indent=1) + ';\n')
    print(f'{sunday}: {data["today"]["service"]}, {len(rows)} rows in "This week"')


if __name__ == '__main__':
    main()
