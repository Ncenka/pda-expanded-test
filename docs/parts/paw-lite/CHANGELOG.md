# Changelog

## 0.1.2 - 2026-12-16

- Fixed: a renamed pin kept the old label text until a load.
- Fixed: unticking custom colours kept the old colour until a load.
- Fixed: Reset in the waypoint window showed the old custom name instead of the default.
- Guarded a possible crash when colouring an icon without a map or minimap spot.

## 0.1.1 - 2026-12-16

- Fixed: a pin on empty ground was lost after removing a waypoint from the same spot.
- Fixed: moved waypoints and deleted pins left invisible marker objects in the save. Ones left by older saves stay.
- Fixed: deleting a pin released the point under the waypoint.
- Fixed: possible crash when a pinned NPC died while its pin window was open.
- Fixed: each opened pin window left a callback registered.

## 0.1.0 - 2026-12-16

- First strip of Personal Adjustable Waypoint 2.4.3: waypoint and map pins only.
