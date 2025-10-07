import csv
from collections import defaultdict

def read_csv(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        rows = []
        for row in reader:
            rows.append(row)
    return rows

def compute_fire_percentage(rows):
    total_fire = 0
    count_40_or_above = 0
    for rec in rows:
        if rec['type'] == 'fire':
            total_fire += 1
            if rec['level'] and float(rec['level']) >= 40:
                count_40_or_above += 1
    if total_fire == 0:
        return 0
    return round((count_40_or_above / total_fire) * 100)

def impute_type_by_weakness(rows):
    weak_to_types = defaultdict(list)
    for rec in rows:
        if rec['weakness'] and rec['type'] != 'NaN':
            weak_to_types[rec['weakness']].append(rec['type'])
    mode_for_weakness = {}
    for weak, types in weak_to_types.items():
        counts = defaultdict(int)
        for t in types:
            counts[t] += 1
        highest = 0
        candidates = []
        for t, cnt in counts.items():
            if cnt > highest:
                highest = cnt
                candidates = [t]
            elif cnt == highest:
                candidates.append(t)
        candidates.sort()
        mode_for_weakness[weak] = candidates[0]
    for rec in rows:
        if rec['type'] == 'NaN' and rec['weakness'] in mode_for_weakness:
            rec['type'] = mode_for_weakness[rec['weakness']]
    return rows

def impute_stats(rows):
    stats_high = {'atk': [], 'def': [], 'hp': []}
    stats_low  = {'atk': [], 'def': [], 'hp': []}
    for rec in rows:
        if rec['level'] and rec['level'] != 'NaN':
            lvl = float(rec['level'])
            target = stats_high if lvl > 40 else stats_low
            for stat in ['atk', 'def', 'hp']:
                if rec[stat] and rec[stat] != 'NaN':
                    target[stat].append(float(rec[stat]))
    avg_high = {}
    avg_low = {}
    for stat in ['atk', 'def', 'hp']:
        if stats_high[stat]:
            avg_high[stat] = round(sum(stats_high[stat]) / len(stats_high[stat]), 1)
        else:
            avg_high[stat] = 0
        if stats_low[stat]:
            avg_low[stat] = round(sum(stats_low[stat]) / len(stats_low[stat]), 1)
        else:
            avg_low[stat] = 0
    for rec in rows:
        if rec['level'] and rec['level'] != 'NaN':
            lvl = float(rec['level'])
            averages = avg_high if lvl > 40 else avg_low
            for stat in ['atk', 'def', 'hp']:
                if rec[stat] == 'NaN':
                    rec[stat] = str(averages[stat])
    return rows

def build_personality_mapping(rows):
    mapping = defaultdict(set)
    for rec in rows:
        typ = rec['type']
        pers = rec['personality']
        if typ and typ != 'NaN' and pers and pers != 'NaN':
            mapping[typ].add(pers)
    result = {}
    for typ, pers_set in mapping.items():
        sorted_pers = list(pers_set)
        sorted_pers.sort()
        result[typ] = sorted_pers
    return result

def compute_avg_hp_stage3(rows):
    hp_vals = []
    for rec in rows:
        if rec['stage'] and rec['stage'] != 'NaN' and float(rec['stage']) == 3.0:
            if rec['hp'] and rec['hp'] != 'NaN':
                hp_vals.append(float(rec['hp']))
    if not hp_vals:
        return 0
    return round(sum(hp_vals) / len(hp_vals))

def save_csv(rows, file_path):
    if rows:
        headers = list(rows[0].keys())
        with open(file_path, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=headers)
            writer.writeheader()
            writer.writerows(rows)

def main():
    data = read_csv('pokemonTrain.csv')
    fire_percent = compute_fire_percentage(data)
    with open('pokemon1.txt', 'w') as f:
        f.write("Percentage of fire type Pokemons at or above level 40 = " + str(fire_percent))
    
    data = impute_type_by_weakness(data)
    data = impute_stats(data)
    save_csv(data, 'pokemonResult.csv')
    
    processed = read_csv('pokemonResult.csv')
    type_personality = build_personality_mapping(processed)
    with open('pokemon4.txt', 'w') as f:
        f.write("Pokemon type to personality mapping:\n\n")
        for t in sorted(type_personality.keys()):
            f.write(f"   {t}: {', '.join(type_personality[t])}\n")
    
    avg_hp = compute_avg_hp_stage3(processed)
    with open('pokemon5.txt', 'w') as f:
        f.write("Average hit point for Pokemons of stage 3.0 = " + str(avg_hp))

if __name__ == "__main__":
    main()