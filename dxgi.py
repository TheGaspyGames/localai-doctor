"""Best-effort read-only DXGI 1.1 inventory on Windows."""
import ctypes as C
import sys
import uuid


def windows_adapters():
    if sys.platform != "win32":
        return []
    from ctypes import wintypes as W

    class Luid(C.Structure):
        _fields_ = [("LowPart", W.DWORD), ("HighPart", W.LONG)]

    class Desc(C.Structure):
        _fields_ = [
            ("Description", W.WCHAR * 128),
            ("VendorId", W.UINT), ("DeviceId", W.UINT),
            ("SubSysId", W.UINT), ("Revision", W.UINT),
            ("DedicatedVideoMemory", C.c_size_t),
            ("DedicatedSystemMemory", C.c_size_t),
            ("SharedSystemMemory", C.c_size_t),
            ("AdapterLuid", Luid), ("Flags", W.UINT),
        ]

    def method(obj, index, result, *args):
        table = C.cast(obj, C.POINTER(C.POINTER(C.c_void_p))).contents
        return C.WINFUNCTYPE(result, C.c_void_p, *args)(table[index])

    def release(obj):
        method(obj, 2, W.ULONG)(obj)

    factory = C.c_void_p()
    try:
        create = C.WinDLL("dxgi.dll").CreateDXGIFactory1
        create.argtypes = [C.c_void_p, C.POINTER(C.c_void_p)]
        create.restype = C.c_long
        iid = (C.c_ubyte * 16).from_buffer_copy(uuid.UUID("770aae78-f26f-4dba-a829-253c83d1b387").bytes_le)
        if create(C.byref(iid), C.byref(factory)) < 0 or not factory.value:
            return []
        cards = []
        try:
            enum = method(factory, 12, C.c_long, W.UINT, C.POINTER(C.c_void_p))
            for index in range(64):
                adapter = C.c_void_p()
                if enum(factory, index, C.byref(adapter)) < 0 or not adapter.value:
                    break
                try:
                    desc = Desc()
                    if method(adapter, 10, C.c_long, C.POINTER(Desc))(adapter, C.byref(desc)) < 0:
                        continue
                    if desc.Flags & 2:
                        continue
                    cards.append({
                        "name": desc.Description,
                        "vram_mib": int(desc.DedicatedVideoMemory) // 1024**2,
                        "shared_system_mib": int(desc.SharedSystemMemory) // 1024**2,
                        "dedicated_system_mib": int(desc.DedicatedSystemMemory) // 1024**2,
                        "source": "DXGI",
                    })
                finally:
                    release(adapter)
        finally:
            release(factory)
        return cards
    except (OSError, AttributeError, ValueError):
        return []
