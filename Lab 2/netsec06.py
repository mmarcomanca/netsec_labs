import numpy as np
import matplotlib.pyplot as plt
import csv

ANCHORSTREAM = 64
TOLLERANZA_S = 0.7

def read_csv(percorso):
    pacchetti = []
    with open(percorso) as file:
        for row in csv.DictReader(file):
            pacchetti.append({
                'number': int(row['No.']),
                't': float(row['Epoch Arrival Time']),
                'stream': int(row['Stream index']),
                'tsval': int(row['TSval']) if row['TSval'] else None,
            })
    return pacchetti

def find_packets(pacchetti):
    packets = []
    for p in pacchetti:
        if p['stream'] == ANCHORSTREAM:
            packets.append(p['number'])
    return packets

def retta_admin(pacchetti, t0):
    ancora = [p for p in pacchetti if p['stream'] == ANCHORSTREAM and p['tsval'] is not None]
    t = np.array([p['t'] - t0 for p in ancora])
    y = np.array([p['tsval'] for p in ancora], dtype=float)
    hz, offset = np.polyfit(t, y, 1)
    return hz, offset

def pacchetti_admin(pacchetti, t0, hz, offset):
    tolleranza = TOLLERANZA_S * hz
    admin = []
    for p in pacchetti:
        if p['tsval'] is None:
            continue
        residuo = p['tsval'] - (offset + hz * (p['t'] - t0))
        if abs(residuo) <= tolleranza:
            admin.append(p)
    return admin


if __name__ == '__main__':
    pacchetti = read_csv('netsec06_data.csv')
    t0 = min(p['t'] for p in pacchetti)

    hz, offset = retta_admin(pacchetti, t0)
    print(f'hz stimato: {hz:.2f}, offset: {offset:.2f}')

    admin = pacchetti_admin(pacchetti, t0, hz, offset)
    print('Pacchetti dell\'admin:', [p['number'] for p in admin])
    print('Stream dell\'admin:', sorted({p['stream'] for p in admin}))

    tutti = [p for p in pacchetti if p['tsval'] is not None]
    fig, ax = plt.subplots()
    ax.scatter([p['t'] - t0 for p in tutti], [p['tsval'] for p in tutti], s=5, c='lightgray', label='tutti')
    ax.scatter([p['t'] - t0 for p in admin], [p['tsval'] for p in admin], s=8, c='red', label='admin')
    ax.set_xlabel('tempo (s)')
    ax.set_ylabel('TSval')
    ax.legend()
    plt.show()
