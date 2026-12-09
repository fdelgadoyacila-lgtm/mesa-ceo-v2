"""Verificación anti-transferencias: inspecciona CADA instrucción de la transacción ANTES de firmar.
Rechaza cualquier movimiento de fondos cuyo destino no sea la propia wallet (o sus cuentas de token asociadas),
cualquier programa fuera de la lista blanca y cualquier cambio de autoridad/delegación.
Única excepción explícita: closeAccount de una cuenta de token propia con destino = la misma wallet (recupera la renta)."""
import base64
import struct

from solders.pubkey import Pubkey
from solders.transaction import VersionedTransaction
from solders.address_lookup_table_account import AddressLookupTable

from . import rpc
from .ajustes import JUP_PROGRAM, SOL_MINT

SYSTEM = "11111111111111111111111111111111"
COMPUTE = "ComputeBudget111111111111111111111111111111"
TOKEN = "TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA"
TOKEN22 = "TokenzQdBNbLqP5VEhdkAS6EPFLC1PHnBqCXEpPxuEb"
ATA_PROG = "ATokenGPvbdGVxr1b2hvZbsiqW5xWH25efTNsLJA8knL"
PERMITIDOS = {SYSTEM, COMPUTE, TOKEN, TOKEN22, ATA_PROG, JUP_PROGRAM}


class TransaccionRechazada(Exception):
    pass


def ata(owner, mint, token_prog=TOKEN):
    return str(Pubkey.find_program_address(
        [bytes(Pubkey.from_string(owner)), bytes(Pubkey.from_string(token_prog)), bytes(Pubkey.from_string(mint))],
        Pubkey.from_string(ATA_PROG))[0])


def cuentas_propias(owner, mints):
    """La wallet y sus cuentas de token asociadas (SPL y Token-2022) para los mints de la operación + WSOL."""
    s = {owner}
    for m in set(mints) | {SOL_MINT}:
        s.add(ata(owner, m, TOKEN))
        s.add(ata(owner, m, TOKEN22))
    return s


def _resolver_claves(tx, alt_cache=None):
    msg = tx.message
    claves = [str(k) for k in msg.account_keys]
    lookups = getattr(msg, "address_table_lookups", None) or []
    escr, lect = [], []
    for lk in lookups:
        k = str(lk.account_key)
        if alt_cache is not None and k in alt_cache:
            addrs = alt_cache[k]
        else:
            info = rpc.cuenta(k)
            if not info:
                raise TransaccionRechazada(f"no se pudo leer la lookup table {k}")
            raw = base64.b64decode(info["data"][0])
            addrs = [str(a) for a in AddressLookupTable.deserialize(raw).addresses]
            if alt_cache is not None:
                alt_cache[k] = addrs
        escr += [addrs[i] for i in lk.writable_indexes]
        lect += [addrs[i] for i in lk.readonly_indexes]
    return claves + escr + lect


def verificar(tx_b64, owner, mints, mint_salida=None, alt_cache=None):
    """Devuelve lista de observaciones si la transacción es aceptable; lanza TransaccionRechazada si no."""
    tx = VersionedTransaction.from_bytes(base64.b64decode(tx_b64))
    claves = _resolver_claves(tx, alt_cache)
    if claves[0] != owner:
        raise TransaccionRechazada(f"el pagador de la comisión {claves[0]} no es la wallet de la mesa")
    propias = cuentas_propias(owner, mints)
    obs = []
    for n, ix in enumerate(tx.message.instructions):
        prog = claves[ix.program_id_index]
        acc = [claves[i] for i in ix.accounts]
        data = bytes(ix.data)
        if prog not in PERMITIDOS:
            raise TransaccionRechazada(f"ix {n}: programa no permitido {prog}")
        if prog == COMPUTE:
            continue
        if prog == SYSTEM:
            tipo = struct.unpack("<I", data[:4])[0] if len(data) >= 4 else -1
            if tipo == 2:   # Transfer de SOL
                if acc[1] not in propias:
                    raise TransaccionRechazada(f"ix {n}: transfer de SOL a tercero {acc[1]}")
                obs.append(f"ix {n}: SOL a cuenta propia (wrap WSOL) OK")
                continue
            raise TransaccionRechazada(f"ix {n}: instrucción de System Program no permitida (tipo {tipo})")
        if prog in (TOKEN, TOKEN22):
            t = data[0] if data else -1
            if t == 3:                                   # Transfer
                if acc[1] not in propias:
                    raise TransaccionRechazada(f"ix {n}: transfer SPL a tercero {acc[1]}")
            elif t == 12:                                # TransferChecked
                if acc[2] not in propias:
                    raise TransaccionRechazada(f"ix {n}: transferChecked SPL a tercero {acc[2]}")
            elif t == 9:                                 # CloseAccount: única excepción, destino = la misma wallet
                if acc[1] != owner or acc[0] not in propias:
                    raise TransaccionRechazada(f"ix {n}: closeAccount con destino {acc[1]} (solo se permite a la propia wallet)")
                obs.append(f"ix {n}: closeAccount propia -> wallet OK")
            elif t == 17:                                # SyncNative
                pass
            elif t == 18:                                # InitializeAccount3 (owner en data[1:33])
                if str(Pubkey.from_bytes(data[1:33])) != owner:
                    raise TransaccionRechazada(f"ix {n}: cuenta de token inicializada para otro dueño")
            else:   # tipos Approve=4, SetAuthority=6, MintTo=7, Burn=8, ApproveChecked=13, etc.
                raise TransaccionRechazada(f"ix {n}: instrucción SPL no permitida (tipo {t})")
            continue
        if prog == ATA_PROG:
            if len(acc) < 4 or acc[2] != owner:
                raise TransaccionRechazada(f"ix {n}: crea cuenta de token para otro dueño ({acc[2] if len(acc) > 2 else '?'})")
            continue
        if prog == JUP_PROGRAM:
            if mint_salida:
                destinos = {owner} | cuentas_propias(owner, [mint_salida])
                if not destinos & set(acc):
                    raise TransaccionRechazada(f"ix {n}: el swap de Jupiter no tiene como destino una cuenta propia")
            obs.append(f"ix {n}: swap Jupiter con destino propio OK")
    return obs
