# UI design

![Chosen design](ui-design.png)

German, values in the mockup are examples. Light shown; dark uses the same structure.

| Topic | Decision |
|---|---|
| Flow picture | ring: car top, PV left, grid right, battery bottom, house centre; dotted lines move with the energy; values under the nodes; layout follows the former portal, own name and colours |
| Icons | [Phosphor](https://phosphoricons.com) (MIT), only the used SVGs plus licence; own power pylon in the same style |
| Colours | black and white; colour for flow dots (by source: PV amber, battery green, grid violet) and ratio bars |
| Theme | header button cycles Auto (follow device), Hell, Dunkel; starts at Auto |
| Navigation | tabs "Übersicht" and "Berichte": bottom on the phone, top on a computer; logout top right |
| Below the flow | switch "Heute / Monat / Gesamt", two ratio bars, four figures |
| Computer | flow left, figures right |
| Reports | power chart, then energy bars, each with its own period and export |
| No data or fault | status shows "Offline" or "Störung", dots stop, old values turn grey |
| Car unplugged | last charge level with its time, no dots |
| Font | system font |
| App icon | white solar panel on amber |
| Login page | same colours and font, one centred card |
| Logout | at once, no confirmation |
| Empty slots | "Folgt in Kürze" |
| Phones | Android offers installation, iPhone by hand ("Zum Home-Bildschirm"), both in README |
| No connection | the browser's error page; the service worker caches nothing |

Rejected: tiles with curve, one big number, RCT red, menu button, ring gauges, web fonts.
