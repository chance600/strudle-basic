import argparse
import socket
import struct

def pad(s):
    b = s.encode('utf-8')
    l = (4 - (len(b) % 4)) % 4
    return b + (b'\x00' * l)

def osc_message(address, args):
    buf = bytearray()
    buf.extend(pad(address))
    typetags = ',' + ''.join('i' if isinstance(a,int) else 'f' if isinstance(a,float) else 's' for a in args)
    buf.extend(pad(typetags))
    for a in args:
        if isinstance(a, int):
            buf.extend(struct.pack('>i', a))
        elif isinstance(a, float):
            buf.extend(struct.pack('>f', a))
        else:
            buf.extend(pad(str(a)))
    return bytes(buf)

def send(host, port, address, args):
    msg = osc_message(address, args)
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.sendto(msg, (host, port))
    finally:
        sock.close()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--host', default='127.0.0.1')
    ap.add_argument('--port', type=int, default=57120)
    ap.add_argument('--address', required=True)
    ap.add_argument('--int', dest='ints', action='append', type=int, default=[])
    ap.add_argument('--float', dest='floats', action='append', type=float, default=[])
    ap.add_argument('--string', dest='strings', action='append', default=[])
    args = ap.parse_args()
    send(args.host, args.port, args.address, (args.ints or []) + (args.floats or []) + (args.strings or []))

if __name__ == '__main__':
    main()
