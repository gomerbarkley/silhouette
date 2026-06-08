# SkySprings Drive Sync Monitor

At the start of every session in this project, check whether any of the source patent or business documents in Google Drive have been revised since they were last copied to the Patent and Business folders. Use `get_file_metadata` on each file ID below and compare `modifiedTime` to the recorded value. If any file is newer, tell the user and offer to copy it.

## Source files to monitor

| File | Drive ID | Modified at last sync |
|------|----------|-----------------------|
| SkySprings_Chiller_Storage_Patent_Draft_v15.docx | `1Q-ATI4gBztXMuNw6fW9-gKBSnlY3YOBe` | 2026-05-31T18:59:00Z |
| SkySprings_Harvester_Patent_Draft_v12.docx | `1QIzwUsb0W-FO2TMoCrqdyHf0NIAnSrdI` | 2026-05-31T18:55:34Z |
| SkySprings Business Plan v5 — June 2026.pdf | `1u13Y9lTigN4nsCQr6BbdkCPiZgedLAel` | 2026-06-07T21:05:48Z |
| SkySprings_BusinessPlan_Addendum_June2026.docx | `1GG2OxVl7XXHjBYndIg2ANvUF9hkCXF4Q` | 2026-06-07T13:51:55Z |
| SkySprings_BusinessPlan_ChapterD_Mesh.docx | `11Jhrlr1MXGhwWtsNJprvXDXlIsIpEPhU` | 2026-06-07T13:51:55Z |
| Franchise Business Model v1.0.pdf | `19LnGh-jG8CdCHgaIKc6iWIzxgA7tuj4p` | 2026-06-04T23:18:24Z |

## Destination folders
- Patent folder ID: `1Thkh84kvuRQOPL5WGN2KvO2LF4dGHQZT`
- Business folder ID: `1Y-VJTWPRTizIleDPnm4RtejOxpQTMWCZ`

## After syncing
Update the "Modified at last sync" timestamps in this table to match the values returned by Drive.
