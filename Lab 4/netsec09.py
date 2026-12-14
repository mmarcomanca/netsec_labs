from scapy.all import rdpcap
from scapy.layers.bluetooth4LE import BTLE_ADV_IND, BTLE_CONNECT_REQ
from scapy.layers.bluetooth import ATT_Read_By_Type_Response, ATT_Handle_Value_Notification

CAPTURE = 'capture-5.pcap'
NAME = b'ENV-MeetingRoom'
LOG_UUID = bytes.fromhex('6e400001b5a3f393e0a9e50e24dc4179')[::-1]

def trova_connessione(pkts):
    for p in pkts:
        if p.haslayer(BTLE_ADV_IND) and NAME in bytes(p):
            adv_a = p[BTLE_ADV_IND].AdvA
    for p in pkts:
        if p.haslayer(BTLE_CONNECT_REQ) and p[BTLE_CONNECT_REQ].AdvA == adv_a:
            return p[BTLE_CONNECT_REQ].AA

def trova_handle(pkts, aa):
    for p in pkts:
        if p.haslayer(ATT_Read_By_Type_Response) and p.access_addr == aa:
            for voce in p[ATT_Read_By_Type_Response].handles:
                if voce.value[3:] == LOG_UUID:
                    return int.from_bytes(voce.value[1:3], 'little')

def raccogli_frammenti(pkts, aa, handle_log):
    frammenti = {}
    for p in pkts:
        if p.haslayer(ATT_Handle_Value_Notification) and p.access_addr == aa:
            notifica = p[ATT_Handle_Value_Notification]
            if notifica.gatt_handle == handle_log:
                seq = int.from_bytes(notifica.value[:2], 'little')
                frammenti[seq] = notifica.value[2:]
    return frammenti

def ricomponi(frammenti):
    return b''.join(frammenti[seq] for seq in sorted(frammenti)).decode()

pkts = rdpcap(CAPTURE)
aa = trova_connessione(pkts)
handle_log = trova_handle(pkts, aa)
frammenti = raccogli_frammenti(pkts, aa, handle_log)
print(ricomponi(frammenti))
