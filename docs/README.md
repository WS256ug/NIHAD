# Project documentation

Start with the root [project README](../README.md), [development plan](../DEVELOPMENT_PLAN.md)
and [development instructions](../AGENTS.md).

## Requirements and architecture

- [Product requirements](requirements/PRODUCT_REQUIREMENTS.md)
- [Features](requirements/FEATURES.md)
- [Database design](architecture/DATABASE_DESIGN.md)

## Feature guides

- [Director of Studies role](guides/DOS_ROLE.md)
- [Islamic Studies](guides/ISLAMIC_STUDIES.md)
- [Nursery progress reports](guides/NURSERY_PROGRESS_REPORTS.md)
- [Student roster import reference](imports/STUDENT_ROSTER_IMPORT_REFERENCE.md)

## Namecheap deployment and corrections

These are task-specific release instructions, not a sequence to run together.
Use the guide for the intended change and inspect the hosted state before applying.

- [Single-set Islamic assessment correction](deployment/NAMECHEAP_ISLAMIC_SINGLE_SET_FIX.md)
- [Existing report aggregation correction](deployment/NAMECHEAP_REPORT_AGGREGATION_FIX.md)
- [Grade-band update](deployment/NAMECHEAP_GRADES_UPDATE.md)
- [Top Class grading repair](deployment/NAMECHEAP_TOP_GRADING_FIX.md)
- [Islamic placements](deployment/NAMECHEAP_ISLAMIC_PLACEMENTS_UPDATE.md)
- [Nursery deployment](deployment/NAMECHEAP_NURSERY_UPDATE.md)
- [Director of Studies deployment](deployment/NAMECHEAP_DOS_UPDATE.md)
- [Class fees](deployment/NAMECHEAP_CLASS_FEES_UPDATE.md)
- [Student portal](deployment/NAMECHEAP_PORTAL_UPDATE.md)
- [Baby/student roster import](deployment/NAMECHEAP_STUDENT_ROSTER_IMPORT.md)
- [Middle roster import](deployment/NAMECHEAP_MIDDLE_ROSTER_IMPORT.md)

Deployment ZIPs retain their packaged instruction filenames. Extracted release
snapshots under `tmp/` and vendor documentation remain with their original files.
Student review records remain in `output/student-review/` alongside their artifacts.
