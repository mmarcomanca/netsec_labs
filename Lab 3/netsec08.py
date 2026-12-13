from scapy.all import rdpcap
from scapy.layers.eap import EAPOL
from scapy.layers.dot11 import Dot11, Dot11CCMP

CAPTURE = 'capture-4.pcap'
EXPENSE_FORM = 'expense-form.txt'
MIC_LEN = 8

def read_pcap(percorso):
    return rdpcap(percorso)

def find_target(pkts):
    visti = {}
    for i in range(len(pkts)):
        p = pkts[i]
        if p.haslayer(EAPOL) and p[EAPOL].install == 1:
            ta = p[Dot11].addr1
            nonce = p[EAPOL].key_nonce
            chiave = (ta, nonce)
            if chiave in visti:
                return ta, visti[chiave], i + 1
            visti[chiave] = i + 1

def calcola_pn(ccmp):
    pn = ccmp.PN0
    pn += ccmp.PN1 * 256
    pn += ccmp.PN2 * 256 ** 2
    pn += ccmp.PN3 * 256 ** 3
    pn += ccmp.PN4 * 256 ** 4
    pn += ccmp.PN5 * 256 ** 5
    return pn

def ccmp_frames(pkts, client):
    frames = []
    for i in range(len(pkts)):
        p = pkts[i]
        if p.haslayer(Dot11CCMP) and p[Dot11].addr2 == client:
            pn = calcola_pn(p[Dot11CCMP])
            dati = bytes(p[Dot11CCMP].data)
            frames.append((pn, i + 1, dati))
    return frames

def split_pn(frames, bound_frame):
    prima = {}
    dopo = {}
    for pn, fn, dati in frames:
        if fn < bound_frame:
            prima[pn] = (fn, dati)
        else:
            dopo[pn] = (fn, dati)
    return prima, dopo

def frame_piu_lungo(gruppo):
    pn_scelto = None
    for pn in gruppo:
        fn, dati = gruppo[pn]
        if pn_scelto is None or len(dati) > len(gruppo[pn_scelto][1]):
            pn_scelto = pn
    return pn_scelto

def xor_bytes(a, b):
    risultato = bytearray()
    for i in range(len(a)):
        risultato.append(a[i] ^ b[i])
    return bytes(risultato)

def trova_coppia_pn(pkts):
    client, handshake1, handshake2 = find_target(pkts)
    frames = ccmp_frames(pkts, client)
    prima, dopo = split_pn(frames, handshake2)
    pn_noto = frame_piu_lungo(prima)
    return prima[pn_noto], dopo[pn_noto]

def recupera_flag(c1, c2):
    with open(EXPENSE_FORM, 'rb') as f:
        plaintext = f.read()

    header_len = len(c1) - MIC_LEN - len(plaintext)
    keystream = xor_bytes(c1[header_len:header_len + len(plaintext)], plaintext)

    corpo = c2[header_len:len(c2) - MIC_LEN]
    recuperato = xor_bytes(corpo, keystream)
    return recuperato.decode().split('password=')[1]


if __name__ == '__main__':
    pkts = read_pcap(CAPTURE)
    (fn_noto, c1), (fn_login, c2) = trova_coppia_pn(pkts)
    flag = recupera_flag(c1, c2)
    print(flag)
