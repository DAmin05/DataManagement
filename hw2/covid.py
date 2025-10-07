import csv
import re
from collections import defaultdict

def read_csv_file(fname):
    f = open(fname, 'r', encoding='utf-8')
    reader = csv.DictReader(f)
    rows = []
    for row in reader:
        rows.append(row)
    f.close()
    return rows

def update_age_field(rows):
    for rec in rows:
        age_val = rec.get('age', '')
        if age_val and age_val != 'NaN' and '-' in age_val:
            nums = re.findall(r'\d+', age_val)
            if len(nums) == 2:
                avg = round((int(nums[0]) + int(nums[1])) / 2)
                rec['age'] = str(avg)
    return rows

def reformat_date_fields(rows):
    date_fields = ['date_onset_symptoms', 'date_admission_hospital', 'date_confirmation']
    for rec in rows:
        for field in date_fields:
            d_val = rec.get(field, '')
            if d_val and d_val != 'NaN':
                m = re.match(r'(\d{2})\.(\d{2})\.(\d{4})', d_val)
                if m:
                    day, month, year = m.groups()
                    rec[field] = f'{month}.{day}.{year}'
    return rows

def update_geo_coordinates(rows):
    prov_coords = defaultdict(lambda: {'lat': [], 'lon': []})
    for rec in rows:
        prov = rec.get('province', '').strip()
        if prov and prov != 'NaN':
            lat_val = rec.get('latitude', '').strip()
            lon_val = rec.get('longitude', '').strip()
            if lat_val and lat_val != 'NaN':
                try:
                    prov_coords[prov]['lat'].append(float(lat_val))
                except:
                    pass
            if lon_val and lon_val != 'NaN':
                try:
                    prov_coords[prov]['lon'].append(float(lon_val))
                except:
                    pass
    prov_avg = {}
    for prov, coords in prov_coords.items():
        if coords['lat']:
            avg_lat = round(sum(coords['lat']) / len(coords['lat']), 2)
        else:
            avg_lat = None
        if coords['lon']:
            avg_lon = round(sum(coords['lon']) / len(coords['lon']), 2)
        else:
            avg_lon = None
        prov_avg[prov] = {'lat': avg_lat, 'lon': avg_lon}
    for rec in rows:
        prov = rec.get('province', '').strip()
        if prov and prov != 'NaN' and prov in prov_avg:
            if rec.get('latitude', '').strip() == 'NaN' and prov_avg[prov]['lat'] is not None:
                rec['latitude'] = str(prov_avg[prov]['lat'])
            if rec.get('longitude', '').strip() == 'NaN' and prov_avg[prov]['lon'] is not None:
                rec['longitude'] = str(prov_avg[prov]['lon'])
    return rows

def update_city_field(rows):
    prov_city_count = defaultdict(dict)
    for rec in rows:
        prov = rec.get('province', '')
        city_val = rec.get('city', '')
        if prov and prov != 'NaN' and city_val and city_val != 'NaN':
            if city_val in prov_city_count[prov]:
                prov_city_count[prov][city_val] += 1
            else:
                prov_city_count[prov][city_val] = 1
    best_city = {}
    for prov, city_dict in prov_city_count.items():
        if city_dict:
            max_val = None
            for ct in city_dict.values():
                if max_val is None or ct > max_val:
                    max_val = ct
            candidates = []
            for city, cnt in city_dict.items():
                if cnt == max_val:
                    candidates.append(city)
            candidates.sort()
            best_city[prov] = candidates[0]
    for rec in rows:
        prov = rec.get('province', '')
        if rec.get('city', '') == 'NaN' and prov in best_city:
            rec['city'] = best_city[prov]
    return rows

def update_symptoms_field(rows):
    prov_symp_count = defaultdict(dict)
    for rec in rows:
        prov = rec.get('province', '')
        symp_str = rec.get('symptoms', '')
        if prov and prov != 'NaN' and symp_str and symp_str != 'NaN':
            parts = re.split(r';\s*', symp_str)
            for s in parts:
                s = s.strip()
                if s:
                    if s in prov_symp_count[prov]:
                        prov_symp_count[prov][s] += 1
                    else:
                        prov_symp_count[prov][s] = 1
    best_symp = {}
    for prov, symp_dict in prov_symp_count.items():
        if symp_dict:
            max_val = None
            for count in symp_dict.values():
                if max_val is None or count > max_val:
                    max_val = count
            cand = []
            for s, count in symp_dict.items():
                if count == max_val:
                    cand.append(s)
            cand.sort()
            best_symp[prov] = cand[0]
    for rec in rows:
        prov = rec.get('province', '')
        if rec.get('symptoms', '') == 'NaN' and prov in best_symp:
            rec['symptoms'] = best_symp[prov]
    return rows

def write_csv(rows, fname):
    if rows:
        headers = list(rows[0].keys())
        with open(fname, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=headers)
            writer.writeheader()
            for rec in rows:
                writer.writerow(rec)

def main():
    data = read_csv_file('covidTrain.csv')
    data = update_age_field(data)
    data = reformat_date_fields(data)
    data = update_geo_coordinates(data)
    data = update_city_field(data)
    data = update_symptoms_field(data)
    write_csv(data, 'covidResult.csv')

if __name__ == "__main__":
    main()