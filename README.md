# 🛡️ DisasterWatch India
### Hyper-Local Disaster Warning System

A real-time AI-powered disaster warning system that detects
landslides, floods, and earthquakes and broadcasts compressed
alerts to villages in under 2 seconds — even on 2G phones
with no internet.

---

## 🎯 Problem Statement

Every year, landslides and floods in the Himalayan and 
Western Ghat regions of India kill thousands of people. 
Existing warning systems require:
- High-speed internet
- Smartphones
- Centralised infrastructure

Villages in hilly terrain have none of these. A warning 
that arrives 2 minutes late is useless.

---

## 💡 Our Solution

A 3-layer software system that:

1. **Detects** disasters using a multi-source AI fusion 
   model combining seismic, GSM tower, and rainfall data
2. **Compresses** the alert into 48 bits — small enough 
   to send over USSD on any 2G feature phone
3. **Broadcasts** to all towers and LoRa mesh nodes 
   simultaneously — zero single point of failure

---

## 🏆 What Makes This Unique

### Patent Claim — 48-bit Lossless Compression
Standard disaster alerts take 400-600 bits to transmit.
Our algorithm encodes a complete alert including:
- Disaster type (2 bits)
- Severity level (2 bits)  
- Zone ID — 1 of 50 zones (6 bits)
- Evacuation direction (3 bits)
- AI confidence score (7 bits)
- Timestamp (11 bits)
- Error checksum (17 bits)

**Total: 48 bits. 92% smaller than standard messages.**
Fully lossless — verified by checksum on every packet.

### Multi-Source LSTM Fusion Model
Three separate neural network streams — seismic LSTM,
GSM dense layer, rain+slope MLP — fused with an attention
weighting layer that dynamically trusts the most relevant
signal for each scenario.

### Redundant Relay Architecture
Every alert is simultaneously broadcast to:
- Primary tower in danger zone
- 3 nearest neighbouring towers
- 2 LoRa mesh nodes per zone

Even if the primary tower is destroyed by the disaster,
the alert is already live on 5 other devices physically
outside the danger zone.

---

## 🗂️ Project Structure