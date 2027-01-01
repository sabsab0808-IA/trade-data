import hashlib
SOL='So11111111111111111111111111111111111111112'
B58 = '123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz'
def d58(s):
    n = 0
    for c in s: n = n * 58 + B58.index(c)
    return n.to_bytes(32, 'big')
def e58(b):
    n = int.from_bytes(b, 'big'); o = ''
    while n: n, r = divmod(n, 58); o = B58[r] + o
    return '1' * (len(b) - len(b.lstrip(b'\0'))) + o
P = 2 ** 255 - 19; D = -121665 * pow(121666, -1, P) % P
def sur_courbe(b):
    y = int.from_bytes(b, 'little') & (2 ** 255 - 1); x = (y * y - 1) * pow(D * y * y + 1, -1, P) % P
    return x == 0 or pow(x, (P - 1) // 2, P) == 1
def derive(graines, prog):
    for n in range(255, -1, -1):
        h = hashlib.sha256(b''.join(graines) + bytes([n]) + prog + b'ProgramDerivedAddress').digest()
        if not sur_courbe(h): return h
PUMP, AMM = d58('6EF8rrecthR5Dkzon8Nwu78hRvfCKubJ14M5uBEwF6P'), d58('pAMMBay6oceH9fJKBRHGP5D4bD4sWpmSwMn52FMfXEA')
def pool_officiel(mint):
    m = d58(mint); return e58(derive([b'pool', b'\0\0', derive([b'pool-authority', m], PUMP), m, d58(SOL)], AMM))

