"""ASIC company dataset code tables (from the ASIC Company Dataset help file on data.gov.au)."""

TYPES = {
    "APTY": "Australian proprietary company",
    "APUB": "Australian public company",
    "FNOS": "Foreign company registered in Australia",
    "RACN": "Registrable Australian corporation",
}

CLASSES = {
    "LMSH": "Limited by shares",
    "LMGT": "Limited by guarantee",
    "LMSG": "Limited by shares and guarantee",
    "NLIA": "No liability company",
    "UNLM": "Unlimited company",
    "NONE": "No equivalent Australian liability",
}

SUB_CLASSES = {
    "EXPT": "Exempt proprietary company",
    "HUNT": "Proprietary home unit company",
    "LISN": "Licensed to omit 'Limited' from name",
    "LISS": "Licensed to omit 'Limited' - superannuation trustee company",
    "LIST": "Listed public company",
    "NEXT": "Non-exempt proprietary company",
    "NLTD": "Non-profit public company without 'Limited'",
    "NONE": "Unknown",
    "PNPC": "Proprietary non-profit company",
    "PROP": "Proprietary other",
    "PSTC": "Proprietary superannuation trustee company",
    "PUBF": "Foreign company required to lodge a balance sheet",
    "RACA": "Registrable Australian corporation - association",
    "RACO": "Registrable Australian corporation - non association",
    "STFI": "Public company - small transferring financial institution",
    "ULSN": "Unlisted public - non-profit company",
    "ULSS": "Unlisted public - superannuation trustee company",
    "ULST": "Unlisted public company",
}

STATUSES = {
    "REGD": "Registered",
    "DRGD": "Deregistered",
    "EXAD": "External administration (receivership/liquidation)",
    "NOAC": "Not active",
    "NRGD": "Not registered",
    "PROV": "Provisional",
    "SOFF": "Strike-off action in progress",
    "DISS": "Dissolved by special Act of Parliament",
    "DIV3": "Transferred registration via Div 3",
    "PEND": "Pending - schemes",
    "CNCL": "Cancelled - transferred to another law",
}
