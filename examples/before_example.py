# Bad code example - needs refactoring

import json
import os

def process(d):
    r = []
    for i in d:
        if i['type'] == 'A':
            x = i['val'] * 1.16
            if x > 100:
                r.append({'name': i['name'], 'total': x, 'status': 'high'})
            else:
                r.append({'name': i['name'], 'total': x, 'status': 'normal'})
        elif i['type'] == 'B':
            x = i['val'] * 1.08
            if x > 100:
                r.append({'name': i['name'], 'total': x, 'status': 'high'})
            else:
                r.append({'name': i['name'], 'total': x, 'status': 'normal'})
        elif i['type'] == 'C':
            x = i['val'] * 1.21
            if x > 100:
                r.append({'name': i['name'], 'total': x, 'status': 'high'})
            else:
                r.append({'name': i['name'], 'total': x, 'status': 'normal'})
    return r

def save(data, fn):
    f = open(fn, 'w')
    f.write(json.dumps(data))
    f.close()

def load(fn):
    f = open(fn, 'r')
    d = json.loads(f.read())
    f.close()
    return d

def main():
    data = load('input.json')
    result = process(data)
    save(result, 'output.json')
    print('done')
    for r in result:
        if r['status'] == 'high':
            print(f"WARNING: {r['name']} = {r['total']}")

main()
