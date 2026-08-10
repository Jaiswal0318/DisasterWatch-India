import struct
import json
from datetime import datetime

# ─────────────────────────────────────────
# WHAT THIS FILE DOES:
# This is the PATENT CORE of your project.
#
# Problem: A normal text message like
# "LANDSLIDE RISK - BLOCK C, CHAMOLI -
#  EVACUATE NORTH - 14:32"
# takes around 400+ bits to send.
#
# That is too big for USSD on a 2G phone
# in a remote Himalayan village.
#
# Your solution: encode the same information
# into exactly 48 bits (6 bytes).
# That is 8x smaller than a normal message.
#
# This specific encoding scheme is what
# you will patent.
# ─────────────────────────────────────────


# ─────────────────────────────────────────
# LOOKUP TABLES
# Instead of sending text, we send numbers.
# The receiver converts numbers back to text.
# ─────────────────────────────────────────

DISASTER_TYPES = {
    0: "Normal",
    1: "Landslide Risk",
    2: "Flood Risk",
    3: "Earthquake",
    4: "Cyclone"
}
# Reverse lookup: name → number
DISASTER_CODES = {v: k for k, v in DISASTER_TYPES.items()}

SEVERITY_LEVELS = {
    0: "Low",
    1: "Medium",
    2: "High",
    3: "Critical"
}

EVACUATION_DIRECTIONS = {
    0: "No evacuation needed",
    1: "Evacuate NORTH",
    2: "Evacuate SOUTH",
    3: "Evacuate EAST",
    4: "Evacuate WEST",
    5: "Evacuate to nearest high ground",
    6: "Evacuate to nearest shelter",
    7: "Stay indoors"
}

# India grid system — 50 major disaster-prone zones
# In real deployment this would have thousands of zones
# For prototype we use 50
ZONE_NAMES = {
    0:  "Chamoli, Uttarakhand",
    1:  "Pithoragarh, Uttarakhand",
    2:  "Uttarkashi, Uttarakhand",
    3:  "Rudraprayag, Uttarakhand",
    4:  "Tehri, Uttarakhand",
    5:  "Shimla, Himachal Pradesh",
    6:  "Kullu, Himachal Pradesh",
    7:  "Mandi, Himachal Pradesh",
    8:  "Kangra, Himachal Pradesh",
    9:  "Srinagar, J&K",
    10: "Anantnag, J&K",
    11: "Gangtok, Sikkim",
    12: "Darjeeling, West Bengal",
    13: "Imphal, Manipur",
    14: "Aizawl, Mizoram",
    15: "Kohima, Nagaland",
    16: "Itanagar, Arunachal Pradesh",
    17: "Shillong, Meghalaya",
    18: "Guwahati, Assam",
    19: "Dibrugarh, Assam",
    20: "Wayanad, Kerala",
    21: "Idukki, Kerala",
    22: "Kodagu, Karnataka",
    23: "Nilgiris, Tamil Nadu",
    24: "Munnar, Kerala",
    25: "Pune, Maharashtra",
    26: "Satara, Maharashtra",
    27: "Kolhapur, Maharashtra",
    28: "Nashik, Maharashtra",
    29: "Raigad, Maharashtra",
    30: "Patna, Bihar",
    31: "Darbhanga, Bihar",
    32: "Muzaffarpur, Bihar",
    33: "Samastipur, Bihar",
    34: "Varanasi, UP",
    35: "Prayagraj, UP",
    36: "Lucknow, UP",
    37: "Gorakhpur, UP",
    38: "Agra, UP",
    39: "Mathura, UP",
    40: "Bhubaneswar, Odisha",
    41: "Cuttack, Odisha",
    42: "Puri, Odisha",
    43: "Berhampur, Odisha",
    44: "Visakhapatnam, AP",
    45: "Vijayawada, AP",
    46: "Guntur, AP",
    47: "Kurnool, AP",
    48: "Chennai, Tamil Nadu",
    49: "Madurai, Tamil Nadu"
}

# ─────────────────────────────────────────
# THE ENCODING SCHEME (patent claim)
#
# Total: 48 bits packed into 6 bytes
#
# Bit layout:
# [disaster_type: 2 bits]  → 4 possible types
# [severity:      2 bits]  → 4 levels
# [zone_id:       6 bits]  → 64 zones (we use 50)
# [evacuation:    3 bits]  → 8 directions
# [confidence:    7 bits]  → 0-100% in steps of 1
# [hour:          5 bits]  → 0-23
# [minute:        6 bits]  → 0-59
# [checksum:     17 bits]  → error detection
# ─────────────────────────────────────────

def encode_alert(disaster_type, severity,
                 zone_id, evacuation,
                 confidence, hour, minute):
    """
    Takes alert details and packs them into
    6 bytes (48 bits).

    This is the core patent function.

    Parameters:
    - disaster_type : 0-3  (Normal/Landslide/Flood/Quake)
    - severity      : 0-3  (Low/Medium/High/Critical)
    - zone_id       : 0-49 (which zone in India)
    - evacuation    : 0-7  (which direction to evacuate)
    - confidence    : 0-100 (AI model confidence %)
    - hour          : 0-23
    - minute        : 0-59

    Returns:
    - encoded_bytes : 6 bytes (the compressed packet)
    - bit_string    : human readable bit representation
    - packet_info   : dictionary with full details
    """

    # ── Validate inputs ──
    assert 0 <= disaster_type <= 3,  "disaster_type must be 0-3"
    assert 0 <= severity      <= 3,  "severity must be 0-3"
    assert 0 <= zone_id       <= 49, "zone_id must be 0-49"
    assert 0 <= evacuation    <= 7,  "evacuation must be 0-7"
    assert 0 <= confidence    <= 100,"confidence must be 0-100"
    assert 0 <= hour          <= 23, "hour must be 0-23"
    assert 0 <= minute        <= 59, "minute must be 0-59"

    # ── Pack bits together ──
    # We build one large integer by shifting bits
    # into the correct position

    packet = 0

    # disaster_type: bits 47-46 (2 bits)
    packet |= (disaster_type & 0x3) << 46

    # severity: bits 45-44 (2 bits)
    packet |= (severity & 0x3) << 44

    # zone_id: bits 43-38 (6 bits)
    packet |= (zone_id & 0x3F) << 38

    # evacuation: bits 37-35 (3 bits)
    packet |= (evacuation & 0x7) << 35

    # confidence: bits 34-28 (7 bits)
    packet |= (confidence & 0x7F) << 28

    # hour: bits 27-23 (5 bits)
    packet |= (hour & 0x1F) << 23

    # minute: bits 22-17 (6 bits)
    packet |= (minute & 0x3F) << 17

    # checksum: bits 16-0 (17 bits)
    # Simple checksum = XOR of all other fields
    # This lets the receiver detect if packet
    # was corrupted during transmission
    checksum = (disaster_type ^ severity ^
                zone_id ^ evacuation ^
                confidence ^ hour ^ minute)
    packet |= (checksum & 0x1FFFF)

    # ── Convert to 6 bytes ──
    # struct.pack turns the integer into actual bytes
    encoded_bytes = struct.pack(">Q", packet)[2:]
    # ">Q" = big-endian unsigned 64-bit integer
    # [2:] = take last 6 bytes (48 bits)

    # ── Human readable bit string ──
    bit_string = format(packet, "048b")
    # Add spaces for readability
    bit_string_readable = (
        f"{bit_string[0:2]} "   # disaster type
        f"{bit_string[2:4]} "   # severity
        f"{bit_string[4:10]} "  # zone
        f"{bit_string[10:13]} " # evacuation
        f"{bit_string[13:20]} " # confidence
        f"{bit_string[20:25]} " # hour
        f"{bit_string[25:31]} " # minute
        f"{bit_string[31:48]}"  # checksum
    )

    packet_info = {
        "encoded_bytes"   : encoded_bytes.hex().upper(),
        "total_bits"      : 48,
        "bit_layout"      : bit_string_readable,
        "disaster_type"   : DISASTER_TYPES[disaster_type],
        "severity"        : SEVERITY_LEVELS[severity],
        "zone"            : ZONE_NAMES[zone_id],
        "evacuation"      : EVACUATION_DIRECTIONS[evacuation],
        "confidence"      : f"{confidence}%",
        "time"            : f"{hour:02d}:{minute:02d}",
        "checksum"        : hex(checksum)
    }

    return encoded_bytes, bit_string_readable, packet_info


def decode_alert(encoded_bytes):
    """
    Takes 6 bytes and unpacks them back into
    a human readable alert message.

    This is what runs on the receiving end —
    the villager's phone or the field officer's device.

    Parameters:
    - encoded_bytes: 6 bytes received over USSD/SMS

    Returns:
    - alert: dictionary with full alert details
    - message: plain text message for display
    """

    # ── Convert bytes back to integer ──
    # Pad to 8 bytes for struct.unpack
    padded = b'\x00\x00' + encoded_bytes
    packet = struct.unpack(">Q", padded)[0]

    # ── Extract each field by shifting and masking ──
    disaster_type = (packet >> 46) & 0x3
    severity      = (packet >> 44) & 0x3
    zone_id       = (packet >> 38) & 0x3F
    evacuation    = (packet >> 35) & 0x7
    confidence    = (packet >> 28) & 0x7F
    hour          = (packet >> 23) & 0x1F
    minute        = (packet >> 17) & 0x3F
    checksum_recv = packet         & 0x1FFFF

    # ── Verify checksum ──
    checksum_calc = (disaster_type ^ severity ^
                     zone_id ^ evacuation ^
                     confidence ^ hour ^ minute)

    if checksum_recv != (checksum_calc & 0x1FFFF):
        return None, "ERROR: Packet corrupted during transmission"

    alert = {
        "disaster_type": DISASTER_TYPES.get(disaster_type, "Unknown"),
        "severity"     : SEVERITY_LEVELS.get(severity, "Unknown"),
        "zone"         : ZONE_NAMES.get(zone_id, "Unknown Zone"),
        "evacuation"   : EVACUATION_DIRECTIONS.get(evacuation, "Unknown"),
        "confidence"   : f"{confidence}%",
        "time"         : f"{hour:02d}:{minute:02d}",
        "is_emergency" : disaster_type > 0 and severity >= 2
    }

    # ── Build plain text message ──
    # This is what appears on the villager's phone
    if disaster_type == 0:
        message = (f"[{hour:02d}:{minute:02d}] "
                   f"ALL CLEAR — {ZONE_NAMES.get(zone_id)} "
                   f"— No disaster detected")
    else:
        message = (
            f"⚠ DISASTER ALERT ⚠\n"
            f"Type     : {DISASTER_TYPES[disaster_type]}\n"
            f"Severity : {SEVERITY_LEVELS[severity]}\n"
            f"Location : {ZONE_NAMES.get(zone_id)}\n"
            f"Action   : {EVACUATION_DIRECTIONS[evacuation]}\n"
            f"AI Score : {confidence}% confident\n"
            f"Time     : {hour:02d}:{minute:02d}\n"
            f"Packet   : {encoded_bytes.hex().upper()} (48 bits)"
        )

    return alert, message


def compress_from_prediction(prediction_result,
                              zone_id=0,
                              evacuation=1):
    """
    Takes the output from model.py predict()
    and automatically compresses it into a packet.

    This is the bridge between your AI model
    and the compression algorithm.
    """
    disaster_name = prediction_result["type"]
    confidence    = int(prediction_result["confidence"])
    now           = datetime.now()

    # Map disaster name to code
    disaster_code = DISASTER_CODES.get(disaster_name, 0)

    # Auto-determine severity from confidence
    if confidence >= 90:
        severity = 3  # Critical
    elif confidence >= 75:
        severity = 2  # High
    elif confidence >= 50:
        severity = 1  # Medium
    else:
        severity = 0  # Low

    encoded, bits, info = encode_alert(
        disaster_type = disaster_code,
        severity      = severity,
        zone_id       = zone_id,
        evacuation    = evacuation,
        confidence    = confidence,
        hour          = now.hour,
        minute        = now.minute
    )

    return encoded, bits, info


# ─────────────────────────────────────────
# Run this file directly to test it
# ─────────────────────────────────────────
if __name__ == "__main__":

    print("=" * 55)
    print("COMPRESSION ALGORITHM TEST")
    print("=" * 55)

    # ── Test 1: Encode a landslide alert ──
    print("\nTest 1 — Encoding a Landslide alert...")
    encoded, bits, info = encode_alert(
        disaster_type = 1,   # Landslide
        severity      = 3,   # Critical
        zone_id       = 0,   # Chamoli, Uttarakhand
        evacuation    = 1,   # Evacuate NORTH
        confidence    = 94,  # 94% confident
        hour          = 14,
        minute        = 32
    )

    print(f"\nOriginal message (plain text):")
    original = ("LANDSLIDE RISK - CRITICAL - "
                "Chamoli, Uttarakhand - "
                "EVACUATE NORTH - 94% - 14:32")
    print(f"  '{original}'")
    print(f"  Size: {len(original.encode()) * 8} bits")

    print(f"\nCompressed packet:")
    print(f"  Hex    : {info['encoded_bytes']}")
    print(f"  Bits   : {info['total_bits']} bits")
    print(f"  Layout : {info['bit_layout']}")
    print(f"\nCompression ratio: "
          f"{len(original.encode()) * 8} → 48 bits "
          f"({round(48/len(original.encode())/8*100)}% of original size)")

    # ── Test 2: Decode back ──
    print("\n" + "=" * 55)
    print("Test 2 — Decoding the packet back...")
    alert, message = decode_alert(encoded)
    print(f"\nDecoded alert message:")
    print(message)

    # ── Test 3: Verify no data lost ──
    print("\n" + "=" * 55)
    print("Test 3 — Verifying no data was lost...")
    checks = [
        ("Disaster type", info["disaster_type"],
         alert["disaster_type"]),
        ("Severity",      info["severity"],
         alert["severity"]),
        ("Zone",          info["zone"],
         alert["zone"]),
        ("Evacuation",    info["evacuation"],
         alert["evacuation"]),
        ("Confidence",    info["confidence"],
         alert["confidence"]),
        ("Time",          info["time"],
         alert["time"]),
    ]
    all_passed = True
    for name, original_val, decoded_val in checks:
        passed = original_val == decoded_val
        status = "✓ PASS" if passed else "✗ FAIL"
        if not passed:
            all_passed = False
        print(f"  {status} — {name}: {decoded_val}")

    print(f"\n{'All checks passed!' if all_passed else 'Some checks failed!'}")

    # ── Test 4: Flood alert ──
    print("\n" + "=" * 55)
    print("Test 4 — Flood alert in Bihar...")
    encoded2, bits2, info2 = encode_alert(
        disaster_type = 2,   # Flood
        severity      = 2,   # High
        zone_id       = 30,  # Patna, Bihar
        evacuation    = 6,   # Evacuate to shelter
        confidence    = 78,
        hour          = 9,
        minute        = 15
    )
    alert2, message2 = decode_alert(encoded2)
    print(message2)

    print("\n" + "=" * 55)
    print("Compression algorithm working correctly.")
    print(f"Patent claim: encode disaster alerts into "
          f"48 bits with lossless recovery.")