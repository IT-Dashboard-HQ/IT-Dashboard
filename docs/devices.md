# Devices

[Deutsch](de/geraete.md)

You can add anything that has an address in your network: NAS, printer, camera, Raspberry Pi, smart home hub, server. It takes a minute, and you don't have to open a single file.

## Adding one

**Devices**, then **Add device**:

| Field | What goes in | Example |
|---|---|---|
| Name | What it is called throughout the dashboard | Office printer |
| Address | Its address in your network | 192.168.1.60 |
| Type | Decides the symbol | Printer |
| Purpose | Optional, helps the team | In the study |

**Name and address are enough.** You don't need to know a port. The dashboard pings the device to see whether it is online, and adds a button if it finds a web page.

**Test connection** shows at once whether the device answers and what it offers. You can add it even while it is switched off.

## Finding the address

- **In the router:** Open its page and look for "Devices", "Network" or "DHCP". Names and addresses are listed side by side.
- **On the device:** usually under Network, Wi-Fi or About.
- **Tip:** Give important devices a **fixed address** in the router. Otherwise it will change one day and the dashboard reports an outage.

## Watching one particular service (optional)

A Raspberry Pi can be online while Home Assistant on it has stopped. If you want to know that too, open **Watch one particular service** and enter its port. You can add the same device twice: once without a port and once per service.

| Device | Port |
|---|---|
| Anything with a web page | 80 or 443 |
| Home Assistant | 8123 |
| Printer | 80, 443 or 9100 |
| Camera | 80, 443 or 554 |
| MQTT | 1883 |
| Linux server with SSH | 22 |

## What the dashboard does with it

Every 30 seconds it pings the device, or briefly opens a connection to the service you chose. When you add a device without a port, it once looks for common services such as a web page, on this device only. It **never logs in** and changes nothing. A device counts as gone only after two failed attempts in a row. Then the red light goes on in the office.

## Pausing and removing

- **Pause** devices that stay off for longer. There will be no alarm.
- **Remove** deletes only the entry, not the device.
- Internet and your computer cannot be paused.

## Should the team look after a device?

Adding a device only means watching it. If the team should also work on it, tell the head of IT:

> I have added a NAS. What do you need from me so that on-prem can look after it?

The team then suggests access with as few permissions as possible and files a request for it. **Never send a password in the chat.**

## Limits

At most 200 devices with one checked service each. All are checked at the same time, so one that is down does not slow the others. If a device stays away, the dashboard asks less often, but at least every 60 seconds.
