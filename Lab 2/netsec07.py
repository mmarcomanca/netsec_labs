import csv

DOMINIO_C2 = 'syncbridge.example'

def read_csv(percorso):
    pacchetti = []
    with open(percorso) as file:
        for row in csv.DictReader(file):
            pacchetti.append({
                'number': int(row['frame.number']),
                'stream': int(row['tcp.stream']),
                'sni': row['tls.handshake.extensions_server_name'],
                'ja4': row['tls.handshake.ja4'],
            })
    return pacchetti

def find_ja4(pacchetti):
    for p in pacchetti:
        if p['sni'].endswith(DOMINIO_C2):
            return p['ja4']

def pacchetti_malware(pacchetti, ja4):
    malware = []
    for p in pacchetti:
        if p['ja4'] == ja4:
            malware.append(p)
    return malware


if __name__ == '__main__':
    pacchetti = read_csv('netsec07_data.csv')

    ja4 = find_ja4(pacchetti)
    print('JA4 del malware:', ja4)

    malware = pacchetti_malware(pacchetti, ja4)
    token = ''
    for p in malware:
        print(p['number'], p['stream'], p['sni'])
        token += p['sni'].split('.')[0]

    print('Connessioni:', len(malware))
    print(f'netsec{{{token}}}')
