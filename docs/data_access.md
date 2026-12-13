# Getting the EPC data

The EPC bulk download needs a sign-in, so it cannot be scripted here.

1. Go to https://get-energy-performance-data.communities.gov.uk/ and choose **Download files** (the service is in beta, so wording may change).
2. Sign in with GOV.UK One Login and accept the licence terms.
3. Download the **domestic** certificate data (CSV). It covers England and Wales, so the file is large. If the service lets you filter by local authority, these are the authorities that postcodes.io lists for NG districts: Amber Valley, Ashfield, Bassetlaw, Bolsover, Broxtowe, Erewash, Gedling, Mansfield, Melton, Newark and Sherwood, North Kesteven, North West Leicestershire, Nottingham, Rushcliffe, South Kesteven, West Lindsey. Otherwise download the whole file; the cleaner keeps only NG postcodes.
4. Put the downloaded `.csv` or `.zip` files in `data/raw/` (this folder is git-ignored on purpose).
5. Run `python3 scripts/02_clean_epc.py`, then `python3 scripts/03_summarise.py`.

The data dictionary (column definitions) is public: https://get-energy-performance-data.communities.gov.uk/download/data-dictionary?property_type=domestic

If the downloaded columns differ from the dictionary, the cleaner skips the file and prints which columns are missing. Tell me what it says and I will adjust it.
