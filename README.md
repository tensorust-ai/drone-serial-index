# drone-serial-index

The lookup index behind the free drone serial number lookup at https://tools.tensorust.com/drone-serial-lookup : every serial number in the FAA Remote ID Declaration of Compliance listing, sharded by prefix so one serial resolves to make, model and DOC status with two small requests. Rebuilt daily on the `data` branch.

- `docs.json`: every DOC (make, model, series, status, kind, revision, updated) with its declared serial ranges
- `index.json`: shard prefixes
- `s/<prefix>.json.gz`: serial suffix to DOC indexes
- `mfr-codes.json`: ANSI/CTA-2063-A manufacturer codes

Look up a serial in the browser or by API: `https://tools.tensorust.com/api/rid?serial=<serial>`.

Compiled from the FAA UAS Declaration of Compliance public listing via the free faa-remote-id-serials feed (CC BY 4.0). Not an official FAA product. Code MIT; data CC BY 4.0.

Spoofed and cloned Remote ID, multi-receiver fusion and live airspace checks: [UAS Pro](https://uas.tensorust.com/?channel=drone-serial-index&utm_source=drone-serial-index).
